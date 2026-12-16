"""Run the v0.11c auth copy-back block on a stub environment: good refreshed sign-in, '{}', garbage, empty, unchanged."""
import asyncio, base64, json, os, re, tempfile, textwrap
from pathlib import Path

src = open('C:/Users/owner/loop_01372ffd/hunt525_team/kit/team_agent.py', encoding='utf-8').read()
a = src.index('        if self.team == "codex":\n            try:\n                back = ')
b = src.index('        if cls == "record_invalid":\n', a)
body = textwrap.dedent(src[a:b])
fn = "async def copyback(self, environment):\n" + textwrap.indent(body, "    ")


class R:
    def __init__(self, out):
        self.stdout = out


class Env:
    def __init__(self, blob):
        self.blob = blob

    async def exec(self, command, user=None):
        return R(base64.b64encode(self.blob).decode())


def make(d, host):
    class S:
        team, step_no = "codex", 3
        record = Path(d)
        auth_file = str(Path(d) / "auth.json")
    Path(S.auth_file).write_bytes(host)
    return S


ns = {"Path": Path, "os": os, "base64": base64}
exec(fn, ns)
OLD = json.dumps({"tokens": {"refresh_token": "r" * 40, "access_token": "a1"}}).encode()
NEW = json.dumps({"tokens": {"refresh_token": "s" * 40, "access_token": "a2"}}).encode()
cases = [("refreshed", NEW, NEW, True), ("empty object", b"{}", OLD, False), ("garbage", b"\x00not json", OLD, False),
         ("empty", b"", OLD, False), ("short token", json.dumps({"tokens": {"refresh_token": "x"}}).encode(), OLD, False),
         ("unchanged", OLD, OLD, False)]
bad = 0
for name, blob, want, want_prev in cases:
    with tempfile.TemporaryDirectory() as d:
        S = make(d, OLD)
        asyncio.run(ns["copyback"](S, Env(blob)))
        got = Path(S.auth_file).read_bytes()
        prev = Path(S.auth_file + ".prev")
        ok = got == want and prev.exists() == want_prev and (not want_prev or prev.read_bytes() == OLD)
        log = (Path(d) / "steps.log").read_text(encoding="utf-8") if (Path(d) / "steps.log").exists() else ""
        leak = "r" * 40 in log or "s" * 40 in log
        ok = ok and not leak
        if want_prev and os.name != "nt":
            ok = ok and (os.stat(S.auth_file).st_mode & 0o777) == 0o600
        bad += not ok
        print("ok  " if ok else "FAIL", name, "|", log.strip().replace("\n", " ; "))
print("FAILURES", bad, "of", len(cases))
