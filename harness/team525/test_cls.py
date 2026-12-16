"""Pull the v0.11 classification block out of team_agent.py and run it on synthetic step records."""
import re, textwrap
src = open('C:/Users/owner/loop_01372ffd/hunt525_team/kit/team_agent.py', encoding='utf-8').read()
a = src.index('        members = [l for l in head.splitlines() if l.startswith("MEMBER ")]')
b = src.index('            cls = "team_failed"\n') + len('            cls = "team_failed"\n')
body = textwrap.dedent(src[a:b])


class S:
    team, n, step_no = "codex", 4, 7


def classify(head, rc, fenced=True):
    env = {"re": re, "self": S, "head": head, "rc": rc, "fenced": fenced}
    exec(body, env)
    return env["cls"]


def M(i, rc=0, st=1797440000, en=1797440100, tries=1, waits=0, step=7, me=None):
    return f"MEMBER step={step} me={me or 'codex%d' % i} rc={rc} start={st} tries_end={tries} {en} waits={waits}"


def SUM(clean, started=4, of=4, step=7):
    return f"SUMMARY step={step} started={started} of={of} clean={clean}"


cases = [
    ("full", [M(i) for i in (1, 2, 3, 4)] + [SUM(4)], 0, "full_team"),
    ("partial", [M(1), M(2, rc=1), M(3), M(4)] + [SUM(3)], 0, "partial_team"),
    ("failed", [M(i, rc=1) for i in (1, 2, 3, 4)] + [SUM(0)], 1, "team_failed"),
    ("summary lies", [M(i) for i in (1, 2, 3, 4)] + [SUM(0)], 0, "record_invalid"),
    ("dup member", [M(1), M(1), M(3), M(4)] + [SUM(4)], 0, "record_invalid"),
    ("wrong step", [M(1, step=6), M(2), M(3), M(4)] + [SUM(4)], 0, "record_invalid"),
    ("end before start", [M(1, en=1797439000), M(2), M(3), M(4)] + [SUM(4)], 0, "record_invalid"),
    ("zero tries", [M(1, tries=0), M(2), M(3), M(4)] + [SUM(4)], 0, "record_invalid"),
    ("waits over cap", [M(1, waits=1201), M(2), M(3), M(4)] + [SUM(4)], 0, "record_invalid"),
    ("rc 999", [M(1, rc=999), M(2), M(3), M(4)] + [SUM(3)], 0, "record_invalid"),
    ("wrapper rc 2", [M(i) for i in (1, 2, 3, 4)] + [SUM(4)], 2, "record_invalid"),
    ("wrapper rc None", [M(i) for i in (1, 2, 3, 4)] + [SUM(4)], None, "record_invalid"),
    ("blank start", [M(1).replace("start=1797440000", "start="), M(2), M(3), M(4)] + [SUM(4)], 0, "record_invalid"),
    ("repeated field", [M(1) + " rc=1", M(2), M(3), M(4)] + [SUM(4)], 0, "record_invalid"),
    ("superscript digit", [M(1).replace("rc=0", "rc=\u00b9"), M(2), M(3), M(4)] + [SUM(3)], 0, "record_invalid"),
    ("three rows", [M(1), M(2), M(3)] + [SUM(3)], 0, "record_invalid"),
    ("two summaries", [M(i) for i in (1, 2, 3, 4)] + [SUM(4), SUM(4)], 0, "record_invalid"),
    ("wrong team", [M(1, me="claude1"), M(2), M(3), M(4)] + [SUM(4)], 0, "record_invalid"),
]
bad = 0
for name, rows, rc, want in cases:
    got = classify("\n".join(rows), rc)
    ok = got == want
    bad += not ok
    print(("ok  " if ok else "FAIL"), name, got)
print("no fence:", classify("\n".join([M(i) for i in (1, 2, 3, 4)] + [SUM(4)]), 0, fenced=False))
print("FAILURES", bad, "of", len(cases))
