import base64, sys
# usage: build_ship.py out.sh part1.sh [part2.sh ...]; ops/launch.sh is installed as ~/m4t_launch.sh first, by mv (a running launch keeps reading its own copy)
L = base64.b64encode(open("ops/launch.sh", "rb").read()).decode()
parts = ["# swarm-conn-checked: no-brain model-comparison test arm (his 05:59 order); not a seat\n",
         f"echo {L} | base64 -d > ~/m4t_launch.sh.new && chmod +x ~/m4t_launch.sh.new && mv -f ~/m4t_launch.sh.new ~/m4t_launch.sh\n"]
for p in sys.argv[2:]:
    parts.append(open(p, encoding="utf-8").read().replace("\r\n", "\n"))
open(sys.argv[1], "w", newline="\n", encoding="utf-8").write("".join(parts))
print("wrote", sys.argv[1])
