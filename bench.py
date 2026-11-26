#!/usr/bin/env python3
"""Engine-agnostic speed benchmark for any OpenAI-compatible chat server.

Works the same way against llama.cpp (llama-server) and MLX (mlx_lm.server),
so the numbers are comparable. Uses only the Python standard library.

  python3 bench.py run --label llamacpp            # benchmark the running server
  python3 bench.py run --label mlx                 # same, after switching engine
  python3 bench.py compare results/llamacpp.json results/mlx.json

Method: streaming requests, wall-clock timing on the client.
  prefill tok/s = prompt_tokens / time_to_first_token
  gen tok/s     = (completion_tokens - 1) / (last_token_time - first_token_time)
Every request starts with a unique nonce, so no prompt cache can help.
One warm-up run per case is discarded; the median of the rest is reported.
"""
import argparse, json, os, random, statistics, sys, time, urllib.request, uuid

WORDS = ("system network memory kernel thread packet buffer signal vector matrix "
         "compile render deploy cluster storage latency module device channel "
         "process request response database gateway protocol session token cache "
         "window garden river mountain winter summer harbor bridge market station").split()
TASK = ("Ignore the word list above. Write a long, detailed essay about the history "
        "of computing, from mechanical calculators to modern processors. "
        "Do not stop early.")


def build_prompt(n_words):
    nonce = uuid.uuid4().hex
    rnd = random.Random(nonce)
    filler = " ".join(rnd.choice(WORDS) for _ in range(n_words))
    return f"Run id {nonce}.\n{filler}\n\n{TASK}"


def one_request(url, model, prompt, max_tokens, timeout):
    body = {
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
        "stream_options": {"include_usage": True},
        "max_tokens": max_tokens,
        "temperature": 0,
    }
    if model:
        body["model"] = model
    req = urllib.request.Request(
        url.rstrip("/") + "/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    t_first = t_last = None
    chunks = 0
    usage = None
    server_timings = None
    with urllib.request.urlopen(req, timeout=timeout) as resp:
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
                server_timings = ev["timings"]
            for ch in ev.get("choices") or []:
                d = ch.get("delta") or {}
                if d.get("content") or d.get("reasoning_content") or d.get("reasoning"):
                    now = time.perf_counter()
                    if t_first is None:
                        t_first = now
                    t_last = now
                    chunks += 1
    if t_first is None:
        raise RuntimeError("server returned no tokens")
    exact = bool(usage and usage.get("completion_tokens"))
    completion = usage["completion_tokens"] if exact else chunks
    prompt_tokens = (usage or {}).get("prompt_tokens")
    ttft = t_first - t0
    gen_time = t_last - t_first
    return {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion,
        "completion_tokens_exact": exact,
        "ttft_s": ttft,
        "prefill_tps": (prompt_tokens / ttft) if prompt_tokens else None,
        "gen_tps": ((completion - 1) / gen_time) if gen_time > 0 and completion > 1 else None,
        "total_s": t_last - t0,
        "server_timings": server_timings,
    }


def med(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def fmt(v, digits=1):
    return "n/a" if v is None else f"{v:.{digits}f}"


def cmd_run(a):
    cases = [("short", a.short_words), ("long", a.long_words)]
    out = {"label": a.label, "url": a.url, "model": a.model, "runs": a.runs,
           "max_tokens": a.max_tokens, "started": time.strftime("%Y-%m-%d %H:%M:%S"),
           "cases": {}}
    for name, n_words in cases:
        print(f"[{a.label}] case '{name}': warm-up ...", flush=True)
        one_request(a.url, a.model, build_prompt(n_words), a.max_tokens, a.timeout)
        runs = []
        for i in range(a.runs):
            r = one_request(a.url, a.model, build_prompt(n_words), a.max_tokens, a.timeout)
            runs.append(r)
            print(f"  run {i + 1}/{a.runs}: prompt {r['prompt_tokens']} tok, "
                  f"first token {fmt(r['ttft_s'], 2)} s, prefill {fmt(r['prefill_tps'])} tok/s, "
                  f"gen {fmt(r['gen_tps'])} tok/s", flush=True)
        out["cases"][name] = {
            "prompt_tokens": med([r["prompt_tokens"] for r in runs]),
            "ttft_s": med([r["ttft_s"] for r in runs]),
            "prefill_tps": med([r["prefill_tps"] for r in runs]),
            "gen_tps": med([r["gen_tps"] for r in runs]),
            "completion_tokens_exact": all(r["completion_tokens_exact"] for r in runs),
            "runs": runs,
        }
    is_llamacpp = any(r["server_timings"] for c in out["cases"].values() for r in c["runs"])
    out["detected_engine"] = "llama.cpp" if is_llamacpp else "not llama.cpp"
    print(f"\nDetected engine: {out['detected_engine']}")
    if is_llamacpp and "mlx" in a.label.lower():
        print("WARNING: label says MLX, but the server answering on this port is llama.cpp.\n"
              "         Stop llama.cpp and start ./mlx/start.command before measuring MLX.")
    os.makedirs(a.out_dir, exist_ok=True)
    path = os.path.join(a.out_dir, f"{a.label}.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print()
    print_table([out])
    print(f"\nSaved: {path}")


def print_table(results):
    print(f"{'engine':<20}{'case':<7}{'prompt tok':>11}{'first token s':>15}"
          f"{'prefill tok/s':>15}{'gen tok/s':>11}")
    for res in results:
        for name, c in res["cases"].items():
            mark = "" if c.get("completion_tokens_exact", True) else " ~"
            print(f"{res['label']:<20}{name:<7}{fmt(c['prompt_tokens'], 0):>11}"
                  f"{fmt(c['ttft_s'], 2):>15}{fmt(c['prefill_tps']):>15}"
                  f"{fmt(c['gen_tps']):>11}{mark}")
    if any(not c.get("completion_tokens_exact", True)
           for r in results for c in r["cases"].values()):
        print("~ server sent no token usage; tokens counted as stream chunks (approximate)")


def cmd_compare(a):
    import contextlib, io
    results = [json.load(open(p)) for p in a.files]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        print_table(results)
        if len(results) == 2:
            base, other = results
            print(f"\n{other['label']} vs {base['label']}:")
            for name in base["cases"]:
                if name not in other["cases"]:
                    continue
                for key, title in (("gen_tps", "generation"), ("prefill_tps", "prefill")):
                    b, o = base["cases"][name][key], other["cases"][name][key]
                    if b and o:
                        print(f"  {name:<6}{title:<11}{(o / b - 1) * 100:+.0f}%")
    text = buf.getvalue()
    print(text, end="")
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.files[0])),
                                "compare-" + "-vs-".join(r["label"] for r in results) + ".txt")
    with open(out, "w") as f:
        f.write(text)
    print(f"\nSaved: {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="benchmark a running server")
    r.add_argument("--label", required=True, help="name for this engine, e.g. llamacpp or mlx")
    r.add_argument("--url", default="http://127.0.0.1:12345")
    r.add_argument("--model", default=None, help="model id to send (default: server default)")
    r.add_argument("--runs", type=int, default=3)
    r.add_argument("--max-tokens", type=int, default=256)
    r.add_argument("--short-words", type=int, default=20)
    r.add_argument("--long-words", type=int, default=3000)
    r.add_argument("--timeout", type=int, default=1800)
    r.add_argument("--out-dir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "results"))
    r.set_defaults(func=cmd_run)
    c = sub.add_parser("compare", help="print saved results side by side")
    c.add_argument("files", nargs="+")
    c.add_argument("--out", default=None, help="where to save the comparison (default: next to the first file)")
    c.set_defaults(func=cmd_compare)
    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    sys.exit(main())
