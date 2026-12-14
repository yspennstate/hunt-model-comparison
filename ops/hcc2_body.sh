F=$(find ~/.local/share/uv/tools/harbor -path '*harbor/agents*' -name 'claude_code.py' 2>/dev/null | head -1); echo "file=$F"
grep -nE 'Cli|env_var|settings|disallowed|--settings|_extra|def |EnvVar|kwarg' $F | cut -c1-170 | head -50
