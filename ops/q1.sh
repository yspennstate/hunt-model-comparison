echo "$(grep -E "launch|check" ~/m4t/queue/queue.log | tail -4 | cut -c1-120)"; ls ~/m4t/cl_opus55m_nl/STARTED && cat ~/m4t/cl_opus55m_nl/STARTED; docker network ls -q | wc -l
