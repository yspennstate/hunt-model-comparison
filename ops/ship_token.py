"""ship_token.py : move his Claude setup-token from the laptop to the AWS box as ~/m4t/claude_main.env (chmod 600).
The token is never printed. The temporary ship script is removed on both ends. Writes nothing into the repo."""
import base64, os, subprocess, sys, tempfile

TOK = os.path.expanduser("~/.config/claude_main_token/token.txt")
ROUTE = "C:/Users/owner/math_projects/codex_swarm_5705/aws_route.py"
t = open(TOK, encoding="utf-8").read().strip()
if not t.startswith("sk-ant-") or len(t) < 40:
    print("FAILED token file does not look like a setup-token (prefix/length)"); sys.exit(2)
env = f"CLAUDE_CODE_OAUTH_TOKEN={t}\nCLAUDE_FORCE_OAUTH=1\nCLAUDE_CODE_EFFORT_LEVEL=high\n"
b = base64.b64encode(env.encode()).decode()
body = ("# swarm-conn-checked: no-brain model-comparison test arm (his 05:59 order); not a seat\n"
        "umask 077; mkdir -p ~/m4t\n"
        f"echo {b} | base64 -d > ~/m4t/claude_main.env; chmod 600 ~/m4t/claude_main.env\n"
        "echo \"env_lines=$(wc -l < ~/m4t/claude_main.env) mode=$(stat -c %a ~/m4t/claude_main.env)\"\n"
        "grep -q '^CLAUDE_CODE_OAUTH_TOKEN=sk-ant-' ~/m4t/claude_main.env && echo token_prefix_ok\n"
        "rm -f -- \"$0\"\n")
fd, path = tempfile.mkstemp(suffix=".sh", prefix="m4t_tok_")
try:
    with os.fdopen(fd, "w", newline="\n") as fh:
        fh.write(body)
    r = subprocess.run([sys.executable, "-X", "utf8", ROUTE, path, "120", "--agent", "claude-c833554b",
                        "--purpose", "op126 test: install Claude token env on box"],
                       cwd=os.path.dirname(ROUTE), capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=240)
    out = "\n".join(l for l in r.stdout.splitlines() if "sk-ant" not in l)
    print(out[-600:])
finally:
    os.remove(path)
    print("local ship script removed:", not os.path.exists(path))
