import ast
p = 'ops/report.py'
s = open(p, encoding='utf-8', newline='').read()
old1 = '''    state = f"first miss at {miss}" if miss else (f"working on {live}" if live != "-" else "finished")'''
new1 = '''    mrow = next((r for r in graded if num(r["reward"]) != 1.0), None)
    last_exc = (rows[-1].get("exception") or "") if rows else ""
    if mrow is not None:
        why = "out of time" if "AgentTimeoutError" in (mrow.get("exception") or "") else "wrong answer"
        state = f"first miss at {miss} ({why})"
    elif live != "-" and "RuntimeError" in last_exc:
        state = f"cut at {live} by the box (Docker ran out of networks), so {streak} is a lower bound"
    else:
        state = f"working on {live}" if live != "-" else "finished"'''
assert s.count(old1) == 1
s = s.replace(old1, new1)
old2 = '''        "cl_fable_sub": "Claude Fable 5.2 max + Sonnet 5.5 helper, no time limit",'''
new2 = old2 + '''
        "cx63u_nl": "Codex gpt-6.3 ultra, helper allowed, no time limit", "cx62u_nl": "Codex gpt-6.2 ultra, helper allowed, no time limit",'''
assert s.count(old2) == 1
s = s.replace(old2, new2)
ast.parse(s)
open(p, 'w', encoding='utf-8', newline='').write(s)
q = 'ops/pull.sh'
t = open(q, encoding='utf-8', newline='').read()
assert t.count('cl_opus55_adv') == 1
t = t.replace('cl_opus55_adv', 'cl_opus55_adv cx63u_nl cx62u_nl subp_canary subp_canaryf', 1)
t = t.replace('for f in steps.tsv netprobe.txt STARTED DONE; do', 'for f in steps.tsv netprobe.txt STARTED DONE CUT_INFRA; do', 1)
open(q, 'w', encoding='utf-8', newline='').write(t)
print('ok')
