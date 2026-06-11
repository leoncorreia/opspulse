# Hex AI Cell Prompt

Use the single-row result of `queries/ops_copilot_final_context.sql` as your only source of truth.

Do not invent metrics.
Do not infer facts that are not present in the query result.
Do not mention logs, root cause analysis, incident timelines, blast radius, runbooks, or service graphs.

Write a short manager-ready recommendation for an enterprise operations leader.

Use this exact format:

```text
Weekly Ops Recommendation

Top Priority:

Why It Matters:

Evidence:

Recommended Actions:

Expected Impact:
```

Keep the recommendation concise, specific, and action-oriented. Use the supplied evidence to explain why Payments is the top priority, how Security approvals are blocking work, and which high-ARR customer exposure should be addressed first.
