#!/usr/bin/env python3
"""Unattended overnight quality test of both engines.

For each engine in turn (llama.cpp, then MLX) it stops whatever holds the port,
starts that engine's server, waits until it answers, runs quality.py, and stops
the server. At the end it saves a comparison. Everything is logged.

Each task gets two attempts (the model sees the test output after the first), at
reasoning effort "medium". Expect roughly 1.5 to 2.5 hours per engine.

  python3 night.py                       # both engines
  python3 night.py --engines mlx         # only one
  python3 night.py --force               # redo tasks that already have results
  python3 night.py --attempts 1          # single attempt, no second try
  python3 night.py --tag run2            # a separate repeat run: results get the suffix -run2

Before leaving the Mac:
  1. sudo sysctl iogpu.wired_limit_mb=20480      (needs your password, once per boot)
  2. Plug in the charger and keep the lid open. The script keeps the Mac awake.
  3. Save your work: MLX has frozen this machine once.

Results: results/quality-<engine>.json, results/compare-quality-*.txt
Log:     results/night.log, results/night-<engine>-server.log
A run is resumable: start it again and finished tasks are skipped.
Results made with an older test method are moved to results/_archive/ automatically.
"""
import argparse, json, os, signal, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
PORT = 12345
URL = f"http://127.0.0.1:{PORT}"
ENGINES = {
    "llamacpp": os.path.join(HERE, "start.command"),
    "mlx": os.path.join(HERE, "mlx", "start.command"),
}
MAX_RESTARTS = 3          # per engine, after the server dies mid-run
READY_TIMEOUT = 20 * 60   # seconds to wait for a server to load the model


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {msg}"
    print(line, flush=True)
    with open(os.path.join(RESULTS, "night.log"), "a") as f:
        f.write(line + "\n")


def port_pids():
    try:
        out = subprocess.run(["lsof", "-nP", "-t", f"-iTCP:{PORT}", "-sTCP:LISTEN"],
                             capture_output=True, text=True).stdout
        return [int(x) for x in out.split()]
    except (OSError, ValueError):
        return []


def free_port():
    """Stop anything listening on the port (an engine left running)."""
    for sig, wait in ((signal.SIGTERM, 15), (signal.SIGKILL, 5)):
        pids = port_pids()
        if not pids:
            return
        log(f"port {PORT} is busy (pid {pids}); sending {sig.name}")
        for pid in pids:
            try:
                os.kill(pid, sig)
            except OSError:
                pass
        end = time.time() + wait
        while time.time() < end and port_pids():
            time.sleep(1)
    time.sleep(3)   # let the system reclaim the memory


def stop_server(proc):
    if proc.poll() is None:
        for sig, wait in ((signal.SIGTERM, 20), (signal.SIGKILL, 5)):
            try:
                os.killpg(proc.pid, sig)
            except OSError:
                break
            try:
                proc.wait(timeout=wait)
                break
            except subprocess.TimeoutExpired:
                continue
    free_port()


def server_answers():
    """True once the server completes a one-token chat request."""
    body = json.dumps({"messages": [{"role": "user", "content": "hi"}], "max_tokens": 1}).encode()
    req = urllib.request.Request(URL + "/v1/chat/completions", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status == 200
    except Exception:
        return False


def start_server(engine):
    free_port()
    logfile = open(os.path.join(RESULTS, f"night-{engine}-server.log"), "a")
    logfile.write(f"\n===== start {time.strftime('%Y-%m-%d %H:%M:%S')} =====\n"); logfile.flush()
    proc = subprocess.Popen([ENGINES[engine]], stdout=logfile, stderr=subprocess.STDOUT,
                            stdin=subprocess.DEVNULL, start_new_session=True)
    log(f"{engine}: server starting (pid {proc.pid}), waiting for the model to load")
    end = time.time() + READY_TIMEOUT
    while time.time() < end:
        if proc.poll() is not None:
            log(f"{engine}: server exited during start (code {proc.returncode}); "
                f"see results/night-{engine}-server.log")
            return None
        if port_pids() and server_answers():
            log(f"{engine}: server is ready")
            return proc
        time.sleep(5)
    log(f"{engine}: server did not become ready in {READY_TIMEOUT // 60} min")
    stop_server(proc)
    return None


def label_of(engine, a):
    return f"{engine}-{a.tag}" if a.tag else engine


def summary(label):
    try:
        tasks = json.load(open(os.path.join(RESULTS, f"quality-{label}.json")))["tasks"].values()
    except (OSError, ValueError, KeyError):
        return "no results"
    return "solved %d/%d (first try %d), %.0f min" % (
        sum(1 for t in tasks if t["passed"]), len(tasks),
        sum(1 for t in tasks if t.get("solved_on_attempt") == 1),
        sum(t["seconds"] for t in tasks) / 60)


def run_engine(engine, a):
    force = a.force
    cmd = [sys.executable, os.path.join(HERE, "quality.py"), "run", "--label", label_of(engine, a),
           "--url", URL, "--record-errors", "--attempts", str(a.attempts),
           "--reasoning-effort", a.reasoning_effort]
    for attempt in range(MAX_RESTARTS + 1):
        proc = start_server(engine)
        if proc is None:
            return False
        log(f"{engine}: quality test running (attempt {attempt + 1})")
        rc = subprocess.run(cmd + (["--force"] if force and attempt == 0 else [])).returncode
        stop_server(proc)
        if rc == 0:
            log(f"{engine}: quality test finished: {summary(label_of(engine, a))}")
            return True
        log(f"{engine}: quality test stopped (code {rc}); the failed task is recorded, restarting")
    log(f"{engine}: giving up after {MAX_RESTARTS} restarts")
    return False


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--engines", nargs="+", choices=list(ENGINES), default=["llamacpp", "mlx"])
    p.add_argument("--force", action="store_true", help="redo tasks that already have results")
    p.add_argument("--tag", default="", help="suffix for result names, to keep repeat runs apart (e.g. run2)")
    p.add_argument("--attempts", type=int, default=2, choices=[1, 2])
    p.add_argument("--reasoning-effort", choices=["low", "medium", "xhigh", "off"], default="medium")
    a = p.parse_args()
    os.makedirs(RESULTS, exist_ok=True)

    awake = None
    try:    # keep the Mac awake for as long as this script lives
        awake = subprocess.Popen(["caffeinate", "-ims", "-w", str(os.getpid())])   # display may sleep
    except OSError:
        pass

    try:    # fail now, not at 3 a.m.: the limit resets on every reboot
        lim = int(subprocess.run(["sysctl", "-n", "iogpu.wired_limit_mb"],
                                 capture_output=True, text=True).stdout.strip() or 0)
        if lim < 20000:
            sys.exit("STOP: GPU memory limit is not raised. Run this, then start again:\n"
                     "  sudo sysctl iogpu.wired_limit_mb=20480")
    except (OSError, ValueError):
        pass

    log(f"night run started: engines {a.engines}" + (f", tag {a.tag}" if a.tag else ""))
    try:
        for engine in a.engines:
            run_engine(engine, a)
    except KeyboardInterrupt:
        log("interrupted by user")
    finally:
        free_port()
        files = [os.path.join(RESULTS, f"quality-{label_of(e, a)}.json") for e in ENGINES]
        files = [f for f in files if os.path.exists(f)]
        if files:
            subprocess.run([sys.executable, os.path.join(HERE, "quality.py"), "compare"] + files)
        log("night run finished")
        if awake:
            awake.terminate()


if __name__ == "__main__":
    main()
