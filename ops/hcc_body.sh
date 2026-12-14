F=$(find ~/.local -path '*harbor*' -name 'claude_code.py' 2>/dev/null | head -1); echo "file=$F"
grep -nE 'def __init__|kwargs|env\[|_env|settings|disallowed|allowed|SUBAGENT|ADVISOR|advisor|extra_env|def create_run_agent_commands|--effort|EFFORT' $F | cut -c1-170 | head -45
~/.local/bin/harbor run --help 2>&1 | grep -iE '\-\-ae|agent-env|--ak|agent-kwarg' | cut -c1-150
J=$(ls -d ~/m4t/cl_opus55h/out/*/task__* | head -1); grep -ohE '"name":"(Agent|Task|Bash|Write|Read|Edit)"' $J/steps/*/agent/claude-code.txt | sort | uniq -c
