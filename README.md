# pareto-49-51-harness

Pareto-optimal engineering agent harness for Physical-Engineering's Last Exam (PLE-Bench).

## Core Pareto Innovations
1. **Strict Lazy MCP Discovery (`DIRECT_MCP_CHARS=6000`):** Prevents 50k-75k input-token schema bloat per turn on MCP-heavy CAD/document/email tasks while keeping `mcp_find`/`mcp_call` instant.
2. **Adaptive Reasoning Effort Escalation:** Uses `low` reasoning effort on early file discovery turns (`0..2`) and escalates to `high` for engineering design, Python verification, and final audit.
3. **Hard-Constraint `G=1` Deterministic Verification Protocol:** Prioritizes zero hard safety/code violations (`s = 0.4*p + 0.6*G*O'`) via container-executed Python verification scripts (`verify_work.py`) checking units, safety margins, and programmatic office/zip file validity.
4. **Single-Context 1-Turn `49/51` Contrarian Audit Gate:** Runs one adversarial self-audit inside the same prefix-cached conversation (avoiding 3x multi-agent token overhead) to catch tight boundary-condition and constraint blind spots before finalizing.
