import ast
src = open('ops/rows.py', encoding='utf-8', newline='').read()
new = open('ops/tc_new.py', encoding='utf-8', newline='').read()
assert '\r' not in src and '\r' not in new
a = src.index('def toks_claude(f):'); b = src.index('def toks_logs(d):')
old_call = 'return toks_claude(f"{d}/claude-code.txt") + [0, 0, 1]'
assert src.count(old_call) == 1
src = src[:a] + new + '\n\n' + src[b:]
src = src.replace(old_call, 'return toks_claude(f"{d}/claude-code.txt")')
ast.parse(src)
open('ops/rows.py', 'w', encoding='utf-8', newline='').write(src)
print('ok')
