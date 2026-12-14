P=~/.local/share/uv/tools/harbor/lib/python3.12/site-packages/harbor
grep -rn "timeout_sec" $P/trial/*.py 2>/dev/null | grep -iE "agent|step" | cut -c1-200 | head -14
grep -rln "TaskConfig.model_validate\|load_task\|Task(" $P/trial/ 2>/dev/null | head -5
grep -rn "def _agent_timeout\|agent_timeout_sec\|_step_timeout" $P/trial/*.py | cut -c1-200 | head -10
