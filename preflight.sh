# Shared safety checks. Sourced by the start scripts; not meant to be run directly.

# 1. Refuse to start if another engine already listens on the port:
#    two copies of the model do not fit in 24 GB.
if lsof -nP -iTCP:12345 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "STOP: something is already listening on port 12345 (another engine?)."
  echo "      Stop it first (Ctrl+C in its window). Check with: lsof -i :12345"
  exit 1
fi

# 2. The GPU memory limit resets on every reboot.
lim=$(sysctl -n iogpu.wired_limit_mb 2>/dev/null)
if [ "${lim:-0}" -lt 20000 ]; then
  echo "STOP: GPU memory limit is not raised (iogpu.wired_limit_mb=${lim:-0})."
  echo "      Run this once after every reboot, then start again:"
  echo "        sudo sysctl iogpu.wired_limit_mb=20480"
  exit 1
fi
