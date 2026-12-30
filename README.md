# Pareto 49/51 Harness (`pareto-49-51-v6`)

Apache-2.0 open-source autonomous engineering agent harness for **Physical-Engineering's Last Exam (PLE-Bench)** targeting `google-cloud/gemini-4-neon` (`29 / 29` public dev tasks verified `ready to submit`, merged dev mean **`0.2734`**, +98.1% above the `0.138` Stage-2 qualification floor).

## Key Architecture (`serve.py`)
1. **Immutable `420,000`-Token Multimodal Prefix Cache (`COMPACT_AT_TOKENS=420000`):** Preserves >90% implicit prompt-cache hit rates across 50+ tool turns while tiling large blueprint/PDF sheets in `2x2` overlapping quadrants (`view_image(..., grid_2x2=True)`).
2. **Lazy MCP Schema Gateway (`DIRECT_MCP_CHARS=6000`):** Compresses bulky multi-service world schemas behind on-demand `mcp_find` and `mcp_call` meta-tools.
3. **0%-LLM Deterministic Reality Gates (`REALITY_GATE_SCRIPT`) & Per-Script Guard (`dirty_scripts`):**
   - **Per-Script Execution Guard (`dirty_scripts`):** Blocks exit until every modified `.py`/`.sh` deliverable generator executes directly with `exit code 0`.
   - **3D C++ IFC4 Mesh-Clash & EXPRESS Schema Gate:** Runs `ifcopenshell.validate.validate(..., express_rules=True)` and C++ `ifcopenshell.geom.tree()` (`clash_intersection_many` + `clash_collision_many`) to block schema/EXPRESS violations and `0.000 m` T-junction B-Rep touches.
   - **Pure-Python ISO-10303-21 STEP & 2D Site Footprint Gate:** Validates integer STEP entity IDs, `(#id)` entity-reference lists, STEP string escaping, building-vs-building overlaps, and 2D `road_clear_of_buildings` clearances even in containers without BIM libraries (`0.000 -> 1.000` on `data-center-site-model`).
   - **Template Blank, Schedule Double-Booking, Archive/Formula & Register-Forfeit Gates:** Rejects unfilled `_____` / `[TBD]` Word/Markdown blanks, overlapping equipment/skid/crew-ID schedule intervals, `#REF!`/`#VALUE!` spreadsheet errors, sparse `<60`-row compliance registers, 1-row drawing-sheet summaries, and zero-mutation MCP enterprise runs.
4. **Zero-Context `49/51` PE Prosecutor (`run_prosecutor_breaker`) & Stage-2 Proxy Resilience:** Spawns an isolated zero-shared-context audit session writing `/tmp/_prosecutor_break.py` to independently falsify governing hard constraints (`G=1`) without Builder confirmation bias, while retrying LiteLLM `403`-wrapped `429/503` quota spikes and preserving on-disk deliverables with `exit code 0` if endpoint retries ever exhaust.
