#!/usr/bin/env python3
"""Quality check for any OpenAI-compatible chat server: 10 coding tasks, graded by unit tests.

Tasks are Exercism exercises from the Aider Polyglot benchmark (see tasks/SOURCE.md).
The model gets the task text and the starting stub, and must return the full
solution file. The answer is saved, then graded by running the task's unit tests.

  python3 quality.py run --label llamacpp      # test the running server
  python3 quality.py run --label mlx           # same, after switching engine
  python3 quality.py compare results/quality-llamacpp.json results/quality-mlx.json

Notes:
  * Grading RUNS THE MODEL'S CODE on this machine (in a temporary folder, 60 s limit).
  * A run is resumable: finished tasks are skipped. Use --force to redo them.
  * One attempt per task, the model's recommended sampling (temperature 0.6),
    thinking left on. Uses only the Python standard library.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS_DIR = os.path.join(HERE, "tasks")

RUNNER = r"""
import json, sys, unittest
suite = unittest.defaultTestLoader.discover(".", pattern="*_test.py")
result = unittest.TestResult()
suite.run(result)
print("RESULT " + json.dumps({"run": result.testsRun, "failures": len(result.failures),
                              "errors": len(result.errors), "ok": result.wasSuccessful()}))
"""


def load_tasks():
    tasks = []
    for d in sorted(glob.glob(os.path.join(TASKS_DIR, "*", ""))):
        name = os.path.basename(os.path.dirname(d))
        tests = glob.glob(os.path.join(d, "*_test.py"))
        if not tests:
            continue
        test_file = tests[0]
        stub_file = test_file[:-len("_test.py")] + ".py"
        tasks.append({
            "name": name,
            "instructions": open(os.path.join(d, "instructions.md")).read(),
            "stub_name": os.path.basename(stub_file),
            "stub": open(stub_file).read(),
            "test_file": test_file,
            "tests_total": len(re.findall(r"^\s*def test_", open(test_file).read(), re.M)),
        })
    return tasks


def build_prompt(t):
    return (f"{t['instructions'].strip()}\n\n"
            f"Implement the solution in the file `{t['stub_name']}`. Its current contents:\n\n"
            f"```python\n{t['stub']}```\n\n"
            "Keep the existing names and signatures: hidden unit tests import them. "
            "Use only the Python standard library.\n"
            f"Reply with the complete final contents of `{t['stub_name']}` "
            "in a single ```python code block.")


def ask(url, model, prompt, a):
    body = {"messages": [{"role": "user", "content": prompt}], "stream": True,
            "stream_options": {"include_usage": True}, "max_tokens": a.max_tokens,
            "temperature": a.temperature, "top_p": 0.95, "top_k": 20}
    if model:
        body["model"] = model
    req = urllib.request.Request(url.rstrip("/") + "/v1/chat/completions",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    content, reasoning, chunks = [], [], 0
    usage = finish = None
    llamacpp = False
    with urllib.request.urlopen(req, timeout=a.timeout) as resp:
        for raw in resp:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                ev = json.loads(data)
            except ValueError:
                continue
            if ev.get("usage"):
                usage = ev["usage"]
            if ev.get("timings"):
                llamacpp = True
            for ch in ev.get("choices") or []:
                if ch.get("finish_reason"):
                    finish = ch["finish_reason"]
                d = ch.get("delta") or {}
                if d.get("content"):
                    content.append(d["content"]); chunks += 1
                r = d.get("reasoning_content") or d.get("reasoning")
                if r:
                    reasoning.append(r); chunks += 1
    return {"content": "".join(content), "reasoning": "".join(reasoning),
            "seconds": time.perf_counter() - t0, "finish_reason": finish,
            "completion_tokens": (usage or {}).get("completion_tokens") or chunks,
            "llamacpp": llamacpp}


def extract_code(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    if "</think>" in text:                      # unterminated opening tag
        text = text.split("</think>")[-1]
    blocks = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", text, flags=re.S)
    return blocks[-1] if blocks else None


def grade(t, code):
    tmp = tempfile.mkdtemp(prefix="qwen-quality-")
    try:
        open(os.path.join(tmp, t["stub_name"]), "w").write(code)
        shutil.copy(t["test_file"], tmp)
        try:
            p = subprocess.run([sys.executable, "-c", RUNNER], cwd=tmp, capture_output=True,
                               text=True, timeout=60)
        except subprocess.TimeoutExpired:
            return {"passed": False, "tests_passed": 0, "note": "tests timed out (60 s)"}
        m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
        if not m:
            return {"passed": False, "tests_passed": 0, "note": "test runner crashed"}
        r = json.loads(m.group(1))
        bad = r["failures"] + r["errors"]
        if r["run"] < t["tests_total"]:         # import error: tests never ran
            return {"passed": False, "tests_passed": 0, "note": "solution failed to import"}
        return {"passed": r["ok"], "tests_passed": r["run"] - bad, "note": ""}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def cmd_run(a):
    tasks = load_tasks()
    if a.only:
        tasks = [t for t in tasks if t["name"] in a.only]
    os.makedirs(a.out_dir, exist_ok=True)
    path = os.path.join(a.out_dir, f"quality-{a.label}.json")
    answers = os.path.join(a.out_dir, f"quality-{a.label}")
    os.makedirs(answers, exist_ok=True)
    out = {"label": a.label, "url": a.url, "temperature": a.temperature,
           "max_tokens": a.max_tokens, "tasks": {}}
    if os.path.exists(path) and not a.force:
        out = json.load(open(path))
    for i, t in enumerate(tasks, 1):
        if t["name"] in out["tasks"] and not a.force:
            print(f"[{i}/{len(tasks)}] {t['name']}: already done, skipping")
            continue
        print(f"[{i}/{len(tasks)}] {t['name']}: asking the model ...", flush=True)
        try:
            r = ask(a.url, a.model, build_prompt(t), a)
        except Exception as e:  # server stopped, connection lost, timeout
            print(f"      REQUEST FAILED: {e}", flush=True)
            if a.record_errors:
                out["tasks"][t["name"]] = {
                    "passed": False, "tests_passed": 0, "tests_total": t["tests_total"],
                    "note": f"request failed, server stopped? ({type(e).__name__})",
                    "seconds": 0, "completion_tokens": 0, "finish_reason": None, "engine": "unknown"}
                json.dump(out, open(path, "w"), indent=2)
            sys.exit(3)
        if r["llamacpp"] and "mlx" in a.label.lower():
            print("WARNING: label says MLX, but the server on this port is llama.cpp.")
        code = extract_code(r["content"])
        if code is None:
            note = "answer cut off by the token limit" if r["finish_reason"] == "length" else "no code block in the answer"
            g = {"passed": False, "tests_passed": 0, "note": note}
        else:
            g = grade(t, code)
        with open(os.path.join(answers, t["name"] + ".md"), "w") as f:
            f.write(f"# {t['name']} ({a.label})\n\n## Answer\n\n{r['content']}\n\n"
                    f"## Reasoning\n\n{r['reasoning']}\n")
        out["tasks"][t["name"]] = {
            **g, "tests_total": t["tests_total"], "seconds": r["seconds"],
            "completion_tokens": r["completion_tokens"], "finish_reason": r["finish_reason"],
            "engine": "llama.cpp" if r["llamacpp"] else "not llama.cpp"}
        json.dump(out, open(path, "w"), indent=2)
        print(f"      {'PASS' if g['passed'] else 'FAIL'}  tests {g['tests_passed']}/{t['tests_total']}"
              f"  {r['seconds'] / 60:.1f} min  {r['completion_tokens']} tokens  {g['note']}", flush=True)
    print()
    print_table([out])
    print(f"\nSaved: {path}\nAnswers: {answers}/")


def print_table(results):
    names = sorted({n for r in results for n in r["tasks"]})
    head = f"{'task':<14}" + "".join(f"{r['label'][:22]:>24}" for r in results)
    print(head)
    for n in names:
        row = f"{n:<14}"
        for r in results:
            t = r["tasks"].get(n)
            cell = "-" if not t else (f"{'PASS' if t['passed'] else 'FAIL'} "
                                      f"{t['tests_passed']}/{t['tests_total']} {t['seconds'] / 60:.1f}m")
            row += f"{cell:>24}"
        print(row)
    row = f"{'SOLVED':<14}"
    for r in results:
        solved = sum(1 for t in r["tasks"].values() if t["passed"])
        mins = sum(t["seconds"] for t in r["tasks"].values()) / 60
        cell = "%d/%d in %.0fm" % (solved, len(r["tasks"]), mins)
        row += f"{cell:>24}"
    print(row)


def cmd_compare(a):
    import contextlib, io
    results = [json.load(open(p)) for p in a.files]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        print_table(results)
        notes = [(r["label"], n, t["note"]) for r in results
                 for n, t in sorted(r["tasks"].items()) if t.get("note")]
        if notes:
            print("\nNotes:")
            for label, n, note in notes:
                print(f"  {label} / {n}: {note}")
    text = buf.getvalue()
    print(text, end="")
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.files[0])),
                                "compare-quality-" + "-vs-".join(r["label"] for r in results) + ".txt")
    with open(out, "w") as f:
        f.write(text)
    print(f"\nSaved: {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="test a running server")
    r.add_argument("--label", required=True, help="name for this engine, e.g. llamacpp or mlx")
    r.add_argument("--url", default="http://127.0.0.1:12345")
    r.add_argument("--model", default=None)
    r.add_argument("--temperature", type=float, default=0.6)
    r.add_argument("--max-tokens", type=int, default=16384)
    r.add_argument("--timeout", type=int, default=3600)
    r.add_argument("--only", nargs="*", help="run only these task names")
    r.add_argument("--force", action="store_true", help="redo tasks that already have a result")
    r.add_argument("--record-errors", action="store_true",
                   help="if a request fails, record the task as failed before exiting (used by night.py)")
    r.add_argument("--out-dir", default=os.path.join(HERE, "results"))
    r.set_defaults(func=cmd_run)
    c = sub.add_parser("compare", help="print saved results side by side")
    c.add_argument("files", nargs="+")
    c.add_argument("--out", default=None, help="where to save the comparison")
    c.set_defaults(func=cmd_compare)
    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    sys.exit(main())
