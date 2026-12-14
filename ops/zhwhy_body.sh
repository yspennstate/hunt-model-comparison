D=~/zh/chainF/c629-chainF-289/steps
ls $D/s014-f01-rc4-20261203-h06-sensor-recovery-11-block-001/solution/ | head; ls $D/s094-f06-rc4-20261204-h06-admission-1018-block-002/solution/
grep -hoE "^(import|from) [a-z_]+" $D/s014-f01-*/solution/*.py 2>/dev/null | sort | uniq -c | head
grep -hE "^(python|g\+\+|gcc|cc|make|\./)" $D/s014-f01-*/solution/solve.sh | cut -c1-80 | sort | uniq -c | head
c=$(docker ps -q --filter ancestor=python:3.12-slim-bookworm | head -1)
docker run --rm --network none -v ~/zh/chainF/c629-chainF-289:/hunt:ro python:3.12-slim-bookworm bash -c "cp -a /hunt/steps/s014-f01-rc4-20261203-h06-sensor-recovery-11-block-001/solution /s && cd /s && bash solve.sh 2>&1 >/dev/null | grep -E 'Error|error|not found' | tail -2 | cut -c1-120"
