# Evaluation results

- Run: `20261108T081926Z`  ·  commit `fd58001` (dirty)
- Python 3.14.3 · mcp 1.29.0 · macOS-26.6.1-arm64-arm-64bit-Mach-O
- Policy 1.1.0 (`1864baffdd4e…`)
- Backends: synthetic, in-process (per-request latency 25.0 ms) · identity: synthetic Keycloak-shaped RS256

Results hold **against the tested scenario set** on synthetic backends; they are not a claim that the system is secure.

## Latency (ms; n=100 paired, interleaved; 10 warm-up discarded)

| Tier | v0 median | v0 p95 | v1 median | v1 p95 | overhead median | overhead p95 |
|---|---|---|---|---|---|---|
| probe | 30.583 | 31.791 | 33.004 | 34.862 | 2.645 | 6.61 |
| T0 | 31.09 | 32.026 | 33.429 | 35.548 | 2.581 | 5.645 |
| T1 | 31.184 | 32.003 | 33.575 | 35.604 | 2.938 | 7.069 |
| T2 | 32.616 | 34.484 | 68.392 | 72.372 | 35.684 | 41.309 |
| T3 | 30.74 | 31.616 | 65.098 | 68.227 | 35.257 | 40.124 |

T3 is measured on the governed retry after approval; human response time is excluded and never blended.

### v1 overhead by component (median ms)

| Tier | token validation | identity | PDP | approval | execution | response gate |
|---|---|---|---|---|---|---|
| probe | 1.036 | 0.039 | 0.104 | 0.001 | 30.752 | 0.055 |
| T0 | 1.149 | 0.049 | 0.132 | 0.001 | 30.394 | 0.139 |
| T1 | 1.14 | 0.046 | 0.15 | 0.001 | 30.891 | 0.09 |
| T2 | 0.993 | 0.041 | 31.255 | 0.001 | 32.438 | 2.074 |
| T3 | 0.713 | 0.033 | 30.742 | 2.023 | 30.632 | 0.199 |
