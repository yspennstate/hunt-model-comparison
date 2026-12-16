"""team_agent.py - Harbor 0.27 custom agent: N CLI agents work one step together in the task container.
(owner orders 16 Dec 10:49 and 14:35.)

Per step Harbor calls run(); we exec one bash in the main container that starts N agents in parallel. They share /team
(channel.log via team_channel.sh, DECISIONS.md, work/), which persists across steps because the container does.
Each agent keeps its own home under /agents/<id> (never in /team).
The team decides who writes the step artifact; the brief says only that agent writes /app/... and the others stop.
Credential: kwarg auth_file = a HOST path (Codex: a ChatGPT-login auth.json; Claude: a file holding the plan token). It is
uploaded once into the container as /agents/.cred (docker cp, mode 600); never in config, env, argv or logs.
No API key is read or passed. Kwargs: team=codex|claude, n=4, brain=0 (brain arm not built yet), max_tries=3, auth_file.
A step whose agents all fail every try raises, so a broken team cannot look like a clean step.
"""
import re
import base64, os, secrets, time
from pathlib import Path

from harbor.agents.base import BaseAgent

KIT = Path(__file__).resolve().parent

CODEX_CMD = ('codex exec --model gpt-6.3-astra -c service_tier="default" -c features.fast_mode=false '
             '-c features.ultrafast_mode=false -c model_reasoning_effort="high" -c tools.web_search=false '
             '--dangerously-bypass-approvals-and-sandbox --skip-git-repo-check -C /app')
CLAUDE_CMD = 'claude -p --effort high --dangerously-skip-permissions --disallowedTools WebSearch,WebFetch'


class TeamAgent(BaseAgent):
    def __init__(self, *args, team: str = "codex", n: int | str = 4, brain: int | str = 0, max_tries: int | str = 3,
                 auth_file: str = "", record_dir: str = "/home/hunt/team525/records", **kwargs):
        super().__init__(*args, **kwargs)
        self.team, self.n, self.brain, self.max_tries = str(team), int(n), int(brain), int(max_tries)
        self.auth_file = str(auth_file)
        if self.team not in ("codex", "claude"):
            raise ValueError(f"team must be codex or claude, got {self.team}")
        if self.brain != 0:
            raise ValueError("brain arm not built yet")
        if self.n < 1 or self.max_tries < 1:
            raise ValueError("n and max_tries must be >= 1")
        if not self.auth_file or not os.path.isfile(self.auth_file):
            raise ValueError("auth_file must name an existing host file")
        self.step_no = 0
        # host-only record, outside every trial mount (logs_dir is bind-mounted into the container)
        self.record = Path(record_dir) / f"{time.strftime('%Y%m%dT%H%M%S')}_{self.team}{self.n}_{secrets.token_hex(3)}"
        self.record.mkdir(parents=True, exist_ok=False)

    @staticmethod
    def name() -> str:
        return "team-agent"

    def version(self) -> str | None:
        return "0.11"

    async def _ok(self, environment, command, user="root"):
        res = await environment.exec(command=command, user=user)
        rc = getattr(res, "return_code", None)
        if rc != 0:
            raise RuntimeError(f"team-agent exec failed rc={rc}: {command[:60]}")
        return res

    async def setup(self, environment) -> None:
        await self._ok(environment, "mkdir -p /team/work /agents /kit && touch /team/channel.log /team/DECISIONS.md && chown -R 1000:1000 /team /agents")
        for f in ("TEAM_BRIEF.md", "team_channel.sh", "team_step.sh"):
            await environment.upload_file(KIT / f, f"/kit/{f}")
        await self._ok(environment, "chmod +x /kit/*.sh")
        # the cut, proved from inside the container before any agent starts: web hosts must fail
        model_host = "https://chatgpt.com" if self.team == "codex" else "https://api.anthropic.com"
        cli = "codex" if self.team == "codex" else "claude"
        probe = ("command -v curl >/dev/null || echo NOCURL; "
                 f"echo CLI $({cli} --version 2>&1 | head -1); "
                 f"if curl -s -m 15 -o /dev/null {model_host}; then echo MODELHOST ok; else echo MODELHOST down; fi; "
                 "for u in https://example.com https://pypi.org; do "
                 "if curl -s -m 8 -o /dev/null $u; then echo REACHED $u; else echo blocked $u; fi; done")
        r = await environment.exec(probe)
        for d in (Path(self.logs_dir), self.record):
            with open(d / "nonet_probe.log", "a", encoding="utf-8") as f:
                f.write(f"rc={r.return_code}\n" + (r.stdout or "") + (r.stderr or ""))
        so = r.stdout or ""
        if r.return_code != 0 or "REACHED" in so or "NOCURL" in so or so.count("blocked https://") != 2 or "MODELHOST ok" not in so:
            raise RuntimeError("network cut failed: " + (r.stdout or "")[-300:])

    async def run(self, instruction, environment, context) -> None:
        self.step_no += 1
        env = {"TEAM": self.team, "TEAM_N": str(self.n), "MAX_TRIES": str(self.max_tries), "STEP_NO": str(self.step_no),
               "AGENT_CMD": CODEX_CMD if self.team == "codex" else CLAUDE_CMD,
               "ANTHROPIC_API_KEY": "", "ANTHROPIC_AUTH_TOKEN": "", "OPENAI_API_KEY": ""}
        if self.step_no == 1:  # the sign-in goes in as a file (docker cp), never as an env value or argv
            await environment.upload_file(Path(self.auth_file), "/agents/.cred")
            await self._ok(environment, "chown 1000:1000 /agents/.cred && chmod 600 /agents/.cred")
            if self.team == "codex":
                await self._ok(environment, "mkdir -p /agents/codex_home && cp /agents/.cred /agents/codex_home/auth.json && chown -R 1000:1000 /agents/codex_home && chmod 600 /agents/codex_home/auth.json")
        if self.team == "claude":
            env["CLAUDE_FORCE_OAUTH"] = "1"
        ins = self.record / f"step_{self.step_no}_instruction.md"
        ins.write_text(instruction, encoding="utf-8")
        await environment.upload_file(ins, f"/team/step_{self.step_no}_instruction.md")
        await self._ok(environment, f"chown 1000:1000 /team/step_{self.step_no}_instruction.md")
        env["STDIN_ARG"] = "-" if self.team == "codex" else ""
        with open(self.record / "steps.log", "a", encoding="utf-8") as f:
            f.write(f"step={self.step_no} trial={self.logs_dir} class=started t0={time.time():.0f}\n")
        fence = secrets.token_hex(8)
        env["FENCE"] = fence
        t0 = time.time()
        trial = str(self.logs_dir)
        try:
            res = await environment.exec(command="bash /kit/team_step.sh", env=env)
        except BaseException as e:  # includes a cancel (asyncio.CancelledError) mid-step
            with open(self.record / "steps.log", "a", encoding="utf-8") as f:
                f.write(f"step={self.step_no} trial={trial} class=infra_exception t0={t0:.0f} t1={time.time():.0f} err={type(e).__name__}\n")
            raise
        rc = getattr(res, "return_code", None)
        full = getattr(res, "stdout", "") or ""
        marker = f"=====FENCE {fence}====="
        fenced = full.count(marker) == 1
        head = full.split(marker)[0] if fenced else ""  # rows the parent wrote before any agent text
        members = [l for l in head.splitlines() if l.startswith("MEMBER ")]
        summ = [l for l in head.splitlines() if l.startswith("SUMMARY ")]
        want = {f"{self.team}{i}" for i in range(1, self.n + 1)}
        mre = re.compile(r"MEMBER step=([0-9]{1,4}) me=([a-z]{5,6})([0-9]{1,2}) rc=([0-9]{1,3}) start=([0-9]{10}) "
                         r"tries_end=([0-9]{1,4}) ([0-9]{10}) waits=([0-9]{1,4})", re.ASCII)
        sre = re.compile(r"SUMMARY step=([0-9]{1,4}) started=([0-9]{1,2}) of=([0-9]{1,2}) clean=([0-9]{1,2})", re.ASCII)
        mm = [mre.fullmatch(l) for l in members]
        sm = [sre.fullmatch(l) for l in summ]
        rows_ok = all(mm) and all(sm) and len(sm) == 1
        who, clean = [], 0
        if rows_ok:
            for m in mm:
                step, team, idx, mrc, st, tries, en, waits = m.groups()
                who.append(team + idx)
                rows_ok = rows_ok and team == self.team and step == str(self.step_no) and int(en) >= int(st) \
                    and int(tries) >= 1 and int(waits) <= 1200 and int(mrc) in (0, 1)
                clean += int(mrc) == 0
            s = sm[0].groups()
            rows_ok = rows_ok and s == (str(self.step_no), str(self.n), str(self.n), str(clean))
        want = {f"{self.team}{i}" for i in range(1, self.n + 1)}
        rc_ok = rc in (0, 1) and (rc == 0) == (clean >= 1)  # the wrapper exits 0 exactly when the full team started and one finished
        if not (fenced and rows_ok and len(members) == self.n and set(who) == want and len(set(who)) == self.n and rc_ok):
            cls = "record_invalid"
        elif clean == self.n:
            cls = "full_team"
        elif clean > 0:
            cls = "partial_team"
        else:
            cls = "team_failed"
        with open(self.record / "steps.log", "a", encoding="utf-8") as f:
            f.write(f"step={self.step_no} trial={trial} class={cls} rc={rc} clean={clean}/{self.n} t0={t0:.0f} t1={time.time():.0f}\n"
                    + "\n".join(members + summ) + "\n")
        try:
            pack = await environment.exec(
                f"cd / && tar czf - team/channel.log team/DECISIONS.md team/step_status.log "
                f"agents/*/step_{self.step_no}_try*.log agents/*/start_{self.step_no} agents/*/end_{self.step_no} "
                f"2>/dev/null | base64 -w0")
            (self.record / f"step_{self.step_no}_logs.tgz").write_bytes(base64.b64decode(pack.stdout or ""))
        except Exception as e:
            (self.record / f"step_{self.step_no}_logs.err").write_text(repr(e))
        if self.team == "codex":
            try:
                back = await environment.exec(command="base64 -w0 /agents/codex_home/auth.json", user="root")
                blob = base64.b64decode(back.stdout or "")
                import json as _json
                j = _json.loads(blob)
                tok = (j.get("tokens") or {}) if isinstance(j, dict) else {}
                if not (isinstance(tok, dict) and isinstance(tok.get("refresh_token"), str) and len(tok["refresh_token"]) > 20):
                    raise ValueError("no refresh token in the container copy; host file kept")
                if blob != Path(self.auth_file).read_bytes():
                    prev = self.auth_file + ".prev"
                    fdp = os.open(prev, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                    with os.fdopen(fdp, "wb") as f:
                        f.write(Path(self.auth_file).read_bytes())
                    tmp = self.auth_file + ".new"
                    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                    with os.fdopen(fd, "wb") as f:
                        f.write(blob)
                    os.replace(tmp, self.auth_file)
                    with open(self.record / "steps.log", "a", encoding="utf-8") as f:
                        f.write(f"step={self.step_no} auth_refreshed_back=1\n")
            except Exception as e:  # a fake or unchanged sign-in lands here; never print the content
                with open(self.record / "steps.log", "a", encoding="utf-8") as f:
                    f.write(f"step={self.step_no} auth_copyback_skipped={type(e).__name__}\n")
        if cls == "record_invalid":
            raise RuntimeError(f"team step {self.step_no}: member record invalid (fence={fenced}, rows={len(members)}, summary={len(summ)})")
        out = full[-4000:]
        if self.logs_dir:
            Path(self.logs_dir).mkdir(parents=True, exist_ok=True)
            with open(Path(self.logs_dir) / "team_steps.log", "a", encoding="utf-8") as f:
                f.write(f"== step {self.step_no} rc={rc}\n{out}\n")
        if rc != 0:
            raise RuntimeError(f"team step {self.step_no} failed rc={rc}: no agent finished a try cleanly or the team was short")
