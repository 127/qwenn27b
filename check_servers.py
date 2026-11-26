#!/usr/bin/env python3
"""Dry run of the overnight scheme: only starts and stops the servers, runs no tests.

For each engine (llama.cpp, then MLX): free the port, start the server, wait until
it answers a one-token request, stop it, confirm the port is free again.
Uses exactly the same start/stop code as night.py. Takes a few minutes.

  python3 check_servers.py
  python3 check_servers.py --engines mlx

Needs the GPU limit raised first:  sudo sysctl iogpu.wired_limit_mb=20480
Log: results/night.log, results/night-<engine>-server.log
"""
import argparse, os, sys, time

import night


def check(engine):
    t0 = time.time()
    proc = night.start_server(engine)
    if proc is None:
        return False, "server did not start (see results/night-%s-server.log)" % engine
    loaded = time.time() - t0
    night.stop_server(proc)
    if proc.poll() is None:
        return False, "server process is still alive after stop"
    if night.port_pids():
        return False, "port %d is still busy after stop" % night.PORT
    return True, "started in %.0f s, answered, stopped, port free" % loaded


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--engines", nargs="+", choices=list(night.ENGINES), default=["llamacpp", "mlx"])
    a = p.parse_args()
    os.makedirs(night.RESULTS, exist_ok=True)
    night.log(f"server check started: engines {a.engines}")
    results = []
    try:
        for engine in a.engines:
            ok, detail = check(engine)
            results.append((engine, ok, detail))
            night.log(f"{engine}: {'OK' if ok else 'FAILED'} - {detail}")
    except KeyboardInterrupt:
        night.log("interrupted by user")
    finally:
        night.free_port()
    print()
    for engine, ok, detail in results:
        print(f"{'OK    ' if ok else 'FAILED'}  {engine:<9} {detail}")
    sys.exit(0 if results and all(ok for _, ok, _ in results) else 1)


if __name__ == "__main__":
    main()
