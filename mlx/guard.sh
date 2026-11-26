# Memory guard. Sourced by mlx/start.command; not meant to be run directly.
# Watches the system once a second and kills the server before macOS freezes:
#   - memory pressure reaches "critical", or
#   - swap grows by more than SWAP_GROWTH_LIMIT_MB since the server started.

SWAP_GROWTH_LIMIT_MB="${SWAP_GROWTH_LIMIT_MB:-3072}"

swap_used_mb() {
  sysctl -n vm.swapusage 2>/dev/null | sed -nE 's/.*used = ([0-9]+)(\.[0-9]+)?M.*/\1/p'
}

guard_watch() {  # $1 = server PID
  local pid="$1" base lvl sw
  base=$(swap_used_mb); base="${base:-0}"
  echo "GUARD: watching memory (swap now ${base} MB, limit +${SWAP_GROWTH_LIMIT_MB} MB)."
  while kill -0 "$pid" 2>/dev/null; do
    sleep 1
    lvl=$(sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null)
    sw=$(swap_used_mb); sw="${sw:-$base}"
    if [ "${lvl:-1}" -ge 4 ]; then
      echo "GUARD: memory pressure is CRITICAL - stopping the server to protect the system."
      kill -9 "$pid" 2>/dev/null; return 1
    fi
    if [ $((sw - base)) -gt "$SWAP_GROWTH_LIMIT_MB" ]; then
      echo "GUARD: swap grew by $((sw - base)) MB - stopping the server to protect the system."
      kill -9 "$pid" 2>/dev/null; return 1
    fi
  done
  return 0
}
