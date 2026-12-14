echo 29 > ~/m4t/queue/NETMAX
f=$(find ~/m4t/cl_adv_canary/out -path '*s0001/agent/claude-code.txt'); grep '"type":"result"' $f | grep -oE '"claude-[a-z0-9-]+":\{"inputTokens":[0-9]+,"outputTokens":[0-9]+,"cacheReadInputTokens":[0-9]+,"cacheCreationInputTokens":[0-9]+[^}]*"thinkingTokens":[0-9]+'
echo "adv iterations sum:"; grep -oE '"type":"advisor_message","model":"[a-z0-9-]+"\},\{"input_tokens":[0-9]+,"output_tokens":[0-9]+' $f | sort -u | head
ls ~/m4t/cl_opus55_adv/STARTED 2>/dev/null && cat ~/m4t/cl_opus55_adv/STARTED; grep cl_opus55_adv ~/m4t/queue/queue.log | tail -2 | cut -c1-120
