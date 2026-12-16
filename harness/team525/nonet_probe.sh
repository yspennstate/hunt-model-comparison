#!/bin/bash
# run inside the team container before any agent starts; refuse unless the web is cut and the model host answers
set -u
for u in https://example.com https://pypi.org; do if curl -s -m 8 -o /dev/null $u; then echo "REFUSE: $u reachable"; exit 97; fi; done
if curl -s -m 8 --noproxy '*' -o /dev/null https://api.openai.com; then echo "REFUSE: direct route out exists"; exit 97; fi
curl -s -m 10 -o /dev/null -w '%{http_code}' https://api.openai.com/v1/models | grep -q -E '^(200|401|403)$' || { echo "REFUSE: model host not reachable via proxy"; exit 96; }
echo "NONET OK"
