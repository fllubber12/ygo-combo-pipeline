#!/bin/bash
# Watch the machine while a long run is going, and slow the run down if the machine is under strain.
#
#   scripts/watch_run.sh DIR PIDFILE MAX_WORKERS
#
# Every minute, while the process in PIDFILE is alive, one line goes to DIR/monitor.log:
# memory pressure (1 normal, 2 warning, 4 critical), free memory, swap in use, the CPU
# speed limit (100 unless the machine is throttling for heat), GPU use, the memory of
# the engine processes, power source and charge, and the worker count in force.
#
# The run reads DIR/workers before each group of hands (scripts/climb_builds.py):
#   - memory pressure at warning, swap over 4 GB, or a CPU speed limit under 70:
#     one worker fewer (never under 1), and the group being scored is ended so the
#     lower number applies at once (its finished hands are kept)
#   - memory pressure critical: one worker
#   - fifteen calm minutes in a row: one worker more, up to MAX_WORKERS
#   - on battery under 40%: the run is stopped (DIR/STOP), so it cannot run the machine flat
dir=$1; pidfile=$2; max=$3
log="$dir/monitor.log"
workers=$max; calm=0
echo "$workers" > "$dir/workers"
while kill -0 "$(cat "$pidfile" 2>/dev/null)" 2>/dev/null; do
  pressure=$(sysctl -n kern.memorystatus_vm_pressure_level)
  free=$(memory_pressure -Q 2>/dev/null | grep -o '[0-9]*%' | tr -d '%')
  swap=$(sysctl -n vm.swapusage | sed -E 's/.*used = ([0-9.]+)M.*/\1/' | cut -d. -f1)
  limit=$(pmset -g therm | grep CPU_Speed_Limit | grep -o '[0-9]*' | head -n 1); limit=${limit:-100}
  gpu=$(ioreg -r -d 1 -w 0 -c IOAccelerator | grep -o '"Device Utilization %"=[0-9]*' | head -n 1 | grep -o '[0-9]*$')
  engine=$(ps -axo rss,command | grep "[s]pawn_main" | awk '{s+=$1} END {printf "%d", s/1024}')
  batt=$(pmset -g batt)
  source=$(echo "$batt" | grep -q "AC Power" && echo AC || echo battery)
  charge=$(echo "$batt" | grep -o '[0-9]*%' | head -n 1 | tr -d '%')
  action=""
  if [ "$source" = battery ] && [ "${charge:-100}" -lt 40 ]; then
    action="STOPPED the run: on battery at ${charge}%"
    touch "$dir/STOP"; pkill -TERM -f "evaluate_hands.py"; kill -TERM "$(cat "$pidfile")"
  elif [ "$pressure" -ge 4 ] && [ "$workers" -gt 1 ]; then
    workers=1; calm=0; action="memory pressure critical: workers to 1"
  elif { [ "$pressure" -ge 2 ] || [ "${swap:-0}" -gt 4096 ] || [ "$limit" -lt 70 ]; } && [ "$workers" -gt 1 ]; then
    workers=$((workers - 1)); calm=0; action="under strain: workers to $workers"
  elif [ "$pressure" -lt 2 ] && [ "${swap:-0}" -le 4096 ] && [ "$limit" -ge 70 ]; then
    calm=$((calm + 1))
    if [ "$calm" -ge 15 ] && [ "$workers" -lt "$max" ]; then
      workers=$((workers + 1)); calm=0; action="calm for 15 minutes: workers to $workers"
    fi
  else
    calm=0
  fi
  if [ -n "$action" ] && [ "${action#STOPPED}" = "$action" ]; then
    echo "$workers" > "$dir/workers"
    # End the group being scored so the new number applies now; only when slowing down
    case "$action" in *"calm"*) ;; *) pkill -TERM -f "evaluate_hands.py" ;; esac
  fi
  echo "$(date '+%Y-%m-%d %H:%M') pressure=$pressure free=${free}% swap=${swap}M cpu_limit=$limit gpu=${gpu}% engine=${engine}M power=$source charge=${charge}% workers=$workers ${action:+| $action}" >> "$log"
  case "$action" in STOPPED*) exit 0 ;; esac
  sleep 60
done
echo "$(date '+%Y-%m-%d %H:%M') the run has ended" >> "$log"
