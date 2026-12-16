"""trim5.py DIR K - keep only the first K [[steps]] tables of DIR/task.toml and the matching steps/ folders (pilot copies)."""
import os, re, shutil, sys

d, k = sys.argv[1], int(sys.argv[2])
p = os.path.join(d, "task.toml")
s = open(p, encoding="utf-8").read()
blocks = s.split("\n[[steps]]\n")
head, steps = blocks[0], blocks[1:]
keep = steps[:k]
names = [re.search(r'name = "([^"]+)"', b).group(1) for b in keep]
open(p, "w", encoding="utf-8", newline="\n").write("\n[[steps]]\n".join([head] + keep) + ("\n" if not keep[-1].endswith("\n") else ""))
for n in os.listdir(os.path.join(d, "steps")):
    if n not in names:
        shutil.rmtree(os.path.join(d, "steps", n))
print("kept", names)
