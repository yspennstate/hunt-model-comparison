T=~/m4t/cl_opus55m_nl/out/2026-12-14__09-07-27
tail -6 $T/task__ApK5628/trial.log | cut -c1-200
echo ---; tail -4 $T/job.log | cut -c1-200
echo ---; docker exec task__apk5628__env-main-1 sh -c 'ls /proc | grep -E "^[0-9]+$" | while read p; do tr "\0" " " < /proc/$p/cmdline 2>/dev/null | cut -c1-100; echo; done' 2>&1 | grep -v "^$" | head -8
date -u +%H:%MZ
