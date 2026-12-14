"""Run ops/pull.sh on the AWS box over the route and write each marked file to data/<arm>/<file>.
usage: python ops/pull.py   (from the repo root)"""
import os, subprocess, sys

ROUTE = "C:/Users/owner/math_projects/codex_swarm_5705/aws_route.py"
here = os.path.dirname(os.path.abspath(__file__))
repo = os.path.dirname(here)
out = subprocess.run([sys.executable, "-X", "utf8", ROUTE, os.path.join(here, "pull.sh"), "180",
                      "--agent", "claude-c833554b", "--purpose", "op126 test: pull results"],
                     cwd=os.path.dirname(ROUTE), capture_output=True, text=True, encoding="utf-8", errors="replace",
                     timeout=300).stdout
if "=====END" not in out:
    print("FAILED pull: no END marker"); print(out[-800:]); sys.exit(2)
cur, buf, wrote = None, [], []
def flush():
    if cur:
        p = os.path.join(repo, "data", cur)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write("".join(buf))
        wrote.append((cur, len(buf)))
for line in out.splitlines(keepends=True):
    if line.startswith("=====FILE "):
        flush(); cur, buf = line[10:].strip(), []
    elif line.startswith("=====END"):
        flush(); cur = None; break
    elif cur and not line.startswith(("[ssm_pty]", "[aws_route]")):
        buf.append(line)
for f, n in wrote:
    print(f"{f}\t{n} lines")
