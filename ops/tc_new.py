def toks_claude(f):
    """Claude Code: returns [in, cached, out, thinking, helper_in, helper_out, n_models]. in = input + cache writes +
    cache reads (the whole prompt, as Codex counts it), cached = cache reads. The main model's tokens come from the
    turn's "result" event; every other model in its modelUsage (the advisor, or the helper subagent) goes to the
    helper columns. A turn cut by the time limit has no result event: then each message's largest usage in the session
    transcripts is summed per model, and the model of the first message is the main one."""
    def tot(u):
        cr = u.get("cache_read_input_tokens", 0) or 0
        return [(u.get("input_tokens", 0) or 0) + (u.get("cache_creation_input_tokens", 0) or 0) + cr, cr,
                u.get("output_tokens", 0) or 0, (u.get("output_tokens_details") or {}).get("thinking_tokens", 0) or 0]
    s = [0, 0, 0, 0, 0, 0, 0]
    models = set()
    for line in open(f, encoding="utf-8", errors="ignore"):
        if '"type":"result"' not in line:
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        u = r.get("usage") or {}
        for i, v in enumerate(tot(u)):
            s[i] += v
        mu = r.get("modelUsage") or {}
        if mu:
            out = u.get("output_tokens") or 0
            main = max(mu, key=lambda k: (mu[k].get("outputTokens", 0) == out, mu[k].get("outputTokens", 0)))
            for k, v in mu.items():
                models.add(k)
                if k != main:
                    s[4] += (v.get("inputTokens", 0) or 0) + (v.get("cacheReadInputTokens", 0) or 0) \
                        + (v.get("cacheCreationInputTokens", 0) or 0)
                    s[5] += v.get("outputTokens", 0) or 0
    if s[0] or s[2]:
        s[6] = len(models) or 1
        return s
    best, first = {}, None
    for sf in sorted(glob.glob(os.path.join(os.path.dirname(f), "sessions", "**", "*.jsonl"), recursive=True)):
        for line in open(sf, encoding="utf-8", errors="ignore"):
            if '"usage"' not in line:
                continue
            try:
                m = json.loads(line).get("message") or {}
            except Exception:
                continue
            u = m.get("usage")
            if not (m.get("id") and u):
                continue
            first = first or m.get("model")
            if (u.get("output_tokens") or 0) >= (best.get(m["id"], ({}, None))[0].get("output_tokens") or 0):
                best[m["id"]] = (u, m.get("model"))
    for u, mdl in best.values():
        t = tot(u)
        models.add(mdl)
        if mdl == first:
            for i in range(4):
                s[i] += t[i]
        else:
            s[4] += t[0]
            s[5] += t[2]
    s[6] = len(models)
    return s
