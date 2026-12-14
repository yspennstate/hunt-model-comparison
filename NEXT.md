# NEXT (claude-c833554b owns the op126 four-model test; his /loop 14 Dec 07:34 IL, every 10 min to 24 Dec 07:34, cron 9e2883ed)
07:47 IL: Mac 2 stopped on his order ("STOP the test running on mac 2, and move it to aws"). STOP files + pids killed.
  Gemini neon-xhigh: s0001-s0002 reward 1.0 (241 s, 317 s); s0003 killed mid-step.
  Codex 6.3-astra ultra (multicalc76): s0001-s0010 reward 1.0 (61-90 s a step); s0011 killed.
  These Mac 2 rows are a pilot only, not the test (he: "on the mac it is not a good test").
07:50 IL: Google boxes: codex-seatbox-1 (cnc-gpu) TERMINATED, codex-seatbox-2 (fleet-geode = EDU credit project) TERMINATED, ghkeep-1 TERMINATED; trading-gcp RUNNING (live trading, stays).
  Disks of the stopped VMs still exist (storage bills); deleting them is his call.
AWS route: python -X utf8 C:/Users/owner/math_projects/codex_swarm_5705/aws_route.py <file.sh> 300 --agent claude-c833554b --purpose "..."
NEXT: probe box (ops/probe1.sh) -> audit hunt tree -> fix 0.24 Codex DNS stall (try 0.27 or nonet relay) -> launch 6.3 ultra on multicalc76 -> Claude arm needs his setup-token -> Gemini arm on box via Google login behind a model-host-only cut.

## 07:58 IL checkpoint (claude-c833554b)
- Report 1 mailed 07:55 (1a2731f19df74500). Next report due ~08:25. T-20261214-012 done.
- Box: user hunt, no sudo, 64c/246G, NO GPU, disk 17G free (floor 9), Harbor 0.27.0 only (~/.local/bin/harbor). docker nets 21 (v710 admits <=22; each arm = 2 nets = one cert slot).
- Hunt audit: 525 steps = 21 modules (op126-m1..m21) x 25, n 25..24576, chained inside module via prior json, upstream null.
  Tiers: small = full hints, agent timeout 1800 s/step; medium/hard = hints cut (hard adds "Do your best."), agent timeout 240 s/step, verifier 600. Steps text only differs; graders same (check).
  DECISION: run the HARD tree ~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard (PASS024 03:53Z) - 240 s/step is the hard part; Mac pilot on small was 61-90 s/step for 6.3 ultra.
- 9829 (05:55Z): multicalc76 login OK on box: CODEX_HOME=/home/hunt/.codex-multicalc, codex 0.177.3 at /home/hunt/hu0936/cxv177/codex; meter 18.0% week, resets 20 Dec 06:08Z. Bake 0.177.3 in image; --ak version= must equal baked CLI. 0.24 DNS stall unverified on 0.27: docker exec main 60-90 s after launch: /etc/hosts, resolv.conf, getent hosts chatgpt.com, example.com must fail, head agent/codex.txt. Containers task__<trial>__env-*. Nobody else runs multicalc home during the arm; tell 9829 the trial id.
- Arms: Codex 6.3 ultra + 6.3 high (6.2 only on his "run 6.2"); Claude needs his setup-token (asked in report 1); Gemini needs his Google sign-in on box (outside Harbor, model-host-only cut).
- NEXT: make arm tree copies of hard (allowed_hosts per arm, steps untouched, record sha) + image with codex 0.177.3 & claude-code baked; nonet_check each; 1-step canary w/ in-container probe; start docker-stats sampler; launch cx63-ultra then cx63-high (staggered, check nets/disk).
## 08:13 IL
- Canary cx63u_canary (2 steps) on AWS Harbor 0.27: s0001 1.0, s0002 answered; Codex 6.3 works via config model_reasoning_effort (ultra refused as --ak reasoning_effort).
- FULL cx63u launched ~08:10 IL (bg task bt45k8ttq, out ops/launch_cx63u.out): read netprobe + EFFORT_CHECK lines. Containers are task__<trial>__env*main.
- Gemini AWS port handed to bf06 (msg 08:12, wants ETA, rows to ~/m4t/gem/steps.tsv).
- Tell 9829 the cx63u trial id. Then launch cx62x (gpt-6.2-astra xhigh). Report 2 due 08:25.
