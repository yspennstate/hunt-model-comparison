"""team_task.py SRC DST --hosts H1,H2,...  - copy op126-v2-hard (the 525-step hunt) for a team run.

Changes, nothing else:
- every [agent] and [steps.agent] timeout_sec line is REMOVED (Harbor 0.27: AgentConfig.timeout_sec defaults None,
  multi_step falls back step -> task -> None, and None means no wait_for limit; codex-10d-142029 read v0.27.0 source,
  16 Dec 14:00Z). His 16 Dec 10:49: "No time limit". [verifier] / [steps.verifier] clocks are untouched.
- every allowed_hosts list ([agent], [environment], every [steps.agent]) is set to exactly --hosts, and the egress
  sidecar extra_hosts in environment/docker-compose.yaml pins exactly those hosts (resolved where this runs: run it on
  the box). Codex team: chatgpt.com,auth.openai.com. Claude team: api.anthropic.com.
Refuses: DST exists; a host that is not a model host; step count != 525; first/last step not s0001/s0525;
fewer than 527 network_mode = "allowlist" lines. Run nonet_check.py on DST afterwards.
"""
import os, re, shutil, socket, sys

MODEL = {"api.anthropic.com", "api.openai.com", "chatgpt.com", "auth.openai.com"}
a = sys.argv[1:]
i = a.index("--hosts"); hosts = [h for h in a[i + 1].split(",") if h]; del a[i:i + 2]
src, dst = a
assert hosts and all(h in MODEL for h in hosts), hosts
if os.path.exists(dst):
    sys.exit(f"{dst} exists: refuse")
steps_dir = sorted(os.listdir(os.path.join(src, "steps")))
assert len(steps_dir) == 525 and steps_dir[0] == "s0001" and steps_dir[-1] == "s0525", (len(steps_dir), steps_dir[:1], steps_dir[-1:])
shutil.copytree(src, dst, symlinks=True)
p = os.path.join(dst, "task.toml")
lines = open(p, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
table, out, n_to, n_host, n_allow, steps, names = None, [], 0, 0, 0, 0, []
for ln in lines:
    s = ln.strip()
    if s.startswith("["):
        table = s
        if s == "[[steps]]":
            steps += 1
    if table == "[[steps]]" and s.startswith("name"):
        names.append(re.findall(r'"([^"]+)"', s)[0])
    if table in ("[agent]", "[steps.agent]") and re.match(r"timeout_sec\s*=", s):
        n_to += 1
        continue
    if table in ("[agent]", "[steps.agent]", "[environment]"):
        if re.match(r'network_mode\s*=\s*"allowlist"', s):
            n_allow += 1
        if re.match(r"allowed_hosts\s*=", s):
            ln = "allowed_hosts = [" + ", ".join(f'"{h}"' for h in hosts) + "]"; n_host += 1
    out.append(ln)
assert steps == 525 and names[0] == "s0001" and names[-1] == "s0525" and names == steps_dir, (steps, names[:1], names[-1:])
assert n_to == 526, n_to
assert n_allow == 527 and n_host == 527, (n_allow, n_host)
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
cp = os.path.join(dst, "environment", "docker-compose.yaml")
c = open(cp, encoding="utf-8").read()
head = c.split("extra_hosts:")[0]
pins = "".join(f'      - "{h}:{socket.gethostbyname(h)}"\n' for h in hosts)
open(cp, "w", encoding="utf-8", newline="\n").write(head + "extra_hosts:\n" + pins)
print(f"team task written: {dst} | steps {steps} | agent clocks removed {n_to} | allowlists {n_allow} set to {hosts}")
