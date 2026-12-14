C=$(docker ps --format '{{.Names}}' | grep -iE 'env-main' | head -40 | while read n; do docker exec $n sh -c 'command -v claude >/dev/null && echo yes' 2>/dev/null | grep -q yes && { echo $n; break; }; done)
echo "container=$C"
docker exec $C sh -c 'claude --version; claude --help 2>&1 | grep -iE "advis|agent|subagent|model|effort|tools" | cut -c1-150'
docker exec $C sh -c 'B=$(readlink -f $(command -v claude)); ls -la $B | cut -c1-120; grep -aoE "(advisorModel|ADVISOR[A-Z_]*|CLAUDE_CODE_SUBAGENT_MODEL|subagentModel|\"advisor\"[^,]{0,40})" $B 2>/dev/null | sort | uniq -c | head -20'
