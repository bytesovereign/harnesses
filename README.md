# Byte Sovereign — Harnesses
Pragmatic AI & software engineering harnesses. No hype, no SaaS tax. Every video ships with a working repo you can clone and run.

## Pillars
- `01-local-ai/` — Local LLM benchmarks, vLLM configs, zero-API RAG
- `02-anti-saas/` — Cloudflare zero-dollar stacks & self-hosted replacements
- `03-agent-swe/` — MCP guardrails & automated test loops
- `04-rl-training/` — Lightweight RL post-training & rollout evals

## Week 1

| Day | Harness | Check |
| --- | --- | --- |
| 1 | [Airplane mode](01-local-ai/airplane-mode-audit/) | Sample a local process's DNS and TCP sockets |
| 2 | [Email routing](02-anti-saas/cloudflare-email-routing/) | Inspect live MX and SPF records |
| 3 | [Pre-commit gate](03-agent-swe/agent-precommit-gate/) | Block a commit on failing checks |
| 4 | [KV cache](01-local-ai/kv-cache-calculator/) | Compare FP16 and Q8_0 memory estimates |
| 5 | [Offline retrieval](01-local-ai/sqlite-local-rag/) | Index text and query local embeddings |
| 6 | [Agent instructions](03-agent-swe/agents-md-template/) | Adapt four repository rules |
| 7 | [Worker API](02-anti-saas/zero-dollar-worker-api/) | Test a JSON endpoint and authenticated webhook locally |

### Additional Week 1 harnesses

- [Structured workflow loop](03-agent-swe/structured-workflow-loop/) validates model output against a strict Pydantic schema and allows up to three corrective retries.
- [Minimal Gym agent](04-rl-training/minimal-gym-agent/) trains a CPU PPO policy in a custom Gymnasium environment and evaluates it separately.
