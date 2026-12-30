# Pareto 49/51 Harness (`pareto-49-51-v5`)

Apache-2.0 open-source autonomous engineering agent harness for **Physical-Engineering's Last Exam (PLE-Bench)** targeting `google-cloud/gemini-4-neon`.

## Key Architecture (`serve.py`)
1. **Immutable `420,000`-Token Multimodal Prefix Cache (`COMPACT_AT_TOKENS=420000`):** Preserves >90% implicit prompt-cache hit rates across 50+ tool turns while tiling large blueprint/PDF sheets in `2x2` overlapping quadrants (`view_image(..., grid_2x2=True)`).
2. **Lazy MCP Schema Gateway (`DIRECT_MCP_CHARS=6000`):** Compresses bulky multi-service world schemas behind on-demand `search_tools` and `call_tool` meta-tools.
3. **0%-LLM Deterministic Reality Gate (`REALITY_GATE_SCRIPT`) & Per-Script Guard (`dirty_scripts`):** Blocks exit until every modified `.py`/`.sh` generator executes cleanly (`exit code 0`), checks `.zip`/`.xlsx` archives for `#REF!`/`#VALUE!` errors, and runs C++ `ifcopenshell.geom.tree()` B-Rep clash checks (`clash_intersection_many` + `clash_collision_many`) on IFC4 deliverables.
4. **Zero-Context `49/51` PE Prosecutor (`run_prosecutor_breaker`):** Spawns an isolated zero-shared-context audit session that writes and executes `/tmp/_prosecutor_break.py` to independently re-derive governing hard constraints (`G=1`) without confirmation bias or Builder prefix-cache invalidation.
