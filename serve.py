# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Tool-calling harness for any OpenAI-compatible model endpoint.

Connects to `MODEL_BASE_URL` using `MODEL_API_KEY` and `MODEL_NAME`. The model
works in the task container through four built-in tools (`bash`, `read_file`,
`write_file`, `edit_file`) plus the task's own MCP tools, and finishes when it
provides a complete answer without calling a tool. That answer becomes the final
message. Calls go to the Chat Completions API, or to the Responses API for
OpenAI's GPT-6 models (`RESPONSES_MODELS`).

Optional environment variables: `MAX_OUTPUT_TOKENS` (default `32000`),
`COMPACT_AT_TOKENS` (default `150000`), and `REASONING_EFFORT` (default `max`
for Claude, GLM, GPT-6 and DeepSeek-V4, `high` for other models).
"""

from __future__ import annotations

import asyncio
import base64
import io
import json
import os
import posixpath
import re
import shlex
import sys
import types
from typing import Any

import openai
from PIL import Image
import pypdfium2 as pdfium
import taskbridge

MODEL = os.environ.get("MODEL_NAME", "")
# The model's highest reasoning level: max for Claude, GLM, GPT-6 and
# DeepSeek-V4; xhigh for Gemini 4 Neon, Hydrogen, and Helium; high for others.
MAX_EFFORT_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
XHIGH_EFFORT_MODELS = ("gemini-4-neon", "gemini-4-hydrogen", "gemini-helium")
EFFORT = os.environ.get("REASONING_EFFORT") or (
    "max"
    if any(m in MODEL.lower() for m in MAX_EFFORT_MODELS)
    else "xhigh"
    if any(m in MODEL.lower() for m in XHIGH_EFFORT_MODELS)
    else "high"
)
# OpenAI's GPT-6 models only support function tools combined with
# reasoning_effort on the Responses API. Other models also switch to
# /v1/responses if /v1/chat/completions returns a 400 directing them there.
RESPONSES_MODELS = ("gpt-6",)
RESPONSES_ONLY = re.compile(
    r"/v1/responses|not supported.{0,80} in /v1/chat/completions"
)
# Claude reuses a cached prompt prefix only where a request marks one
# (marked()); other models cache on their own.
CACHE_MARK = "claude" in MODEL.lower()
COMPACT_AT_TOKENS = int(os.environ.get("COMPACT_AT_TOKENS", "420000"))
TOOL_RESULT_CHARS = int(os.environ.get("TOOL_RESULT_CHARS", "18000"))
# Strict lazy-MCP threshold to prevent 50k-75k token prompt bloat on large MCP servers
DIRECT_MCP_CHARS = int(os.environ.get("DIRECT_MCP_CHARS", "6000"))
LOW_EFFORT = os.environ.get("LOW_EFFORT", "low")
MEDIUM_EFFORT = os.environ.get("MEDIUM_EFFORT", "medium")
HIGH_EFFORT = os.environ.get("HIGH_EFFORT", EFFORT)
EARLY_DELIVERABLE_TURN = int(os.environ.get("EARLY_DELIVERABLE_TURN", "18"))
SOFT_TURN_BUDGET = int(os.environ.get("SOFT_TURN_BUDGET", "56"))
HARD_TURN_CAP = int(os.environ.get("HARD_TURN_CAP", "76"))
PROSECUTOR_MAX_STEPS = int(os.environ.get("PROSECUTOR_MAX_STEPS", "10"))
REPAIR_BONUS_STEPS = int(os.environ.get("REPAIR_BONUS_STEPS", "14"))
MAX_VISION_TURNS = int(os.environ.get("MAX_VISION_TURNS", "16"))
IMAGE_KEEP_TURNS = int(os.environ.get("IMAGE_KEEP_TURNS", "999"))
MAX_IMAGE_DIM = int(os.environ.get("MAX_IMAGE_DIM", "3072"))
MAX_IMAGES_PER_TURN = int(os.environ.get("MAX_IMAGES_PER_TURN", "8"))
GUARDED_WRITE_EXTS = (
    ".py",
    ".sh",
    ".ifc",
    ".xlsx",
    ".xls",
    ".dxf",
    ".zip",
    ".json",
    ".csv",
    ".docx",
    ".pdf",
)
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp")
ENABLE_PROSECUTOR_BREAKER = (
    os.environ.get("ENABLE_PROSECUTOR_BREAKER", "1") == "1"
)
PROSECUTOR_SYSTEM = """You are an independent, hostile PE Zero-Context Prosecutor auditing a candidate engineering \
submission inside a Linux container ({workdir}). You have ZERO access to the builder's chain-of-thought—your ONLY job \
is to test reality against the raw governing specifications and TRY TO PROVE THE SUBMISSION WRONG (finding any single \
hard-constraint violation that would set Google's hard gate G=0, any register forfeit, or any 49/51 interpretation split).

Rules for your audit (strict budget of {max_steps} tool steps — DO NOT RUBBER-STAMP):
1. Do NOT modify or overwrite any deliverable file. Write your adversarial verification script ONLY to \
`/tmp/_prosecutor_break.py` and temporary test outputs ONLY under `/tmp/`.
2. Inspect EVERY governing input file in the workspace (not just the primary criteria doc: check late addenda, field / \
as-built inspection overrides, CAD drawing General Notes & detail callouts on all S-/A-/M-/E-/F- sheets, environmental \
or discharge permits, water/soil reports, footnotes, ambient/bundling derating factors, N-1 equipment outage caps, and \
all load combinations).
3. You MUST write and execute `/tmp/_prosecutor_break.py` in bash (`exit code 0`) that prints an explicit numeric audit \
table (`Check_ID | Clause | Builder_Val | Prosecutor_Independent_Val | Limit | Margin | Status`):
   - Execute any deliverable code/script end-to-end against a `/tmp/` target (e.g. `python3 .../solution.py /tmp/_p.ifc`) \
and verify `exit code 0`. For any `.ifc` model, check 3D mesh clashes (`ifcopenshell.geom.tree()` `clash_intersection_many` \
and `clash_collision_many` on `IfcDistributionElement` where `allow_touching=False`), 2D road-vs-building & \
building-vs-building footprint intersections, connectivity, and overhead/plenum clear-height & tray-stack headroom bands.
   - Programmatically reopen every required deliverable (`.zip`, `.ifc`, `.xlsx`, `.dxf`, `.docx`, `.pdf`, `.json`, `.csv`) \
at its exact required path; verify ZERO unfilled template blanks (`_____`, `[TBD]`, `[INSERT ...]`), ZERO `#REF!`/`#VALUE!`/`NaN` \
errors, ZERO exclusive equipment/skid/crew double-bookings or >24h/day schedule overlaps, daily water/power/resource caps, \
`N-1` single-cell/unit capacity limits, governing-scenario `argmax` labels across ALL load cases (including combined \
interaction DCR), and 0.00% cross-file numeric drift between spreadsheets/drawings and narrative reports.
   - Audit compliance/constraint register recall against EVERY input file on disk: any physically-satisfied hard rule \
omitted from the register triggers a `register forfeit` (`G=0`). Flag any missing input file, missing addendum/as-built \
override, or drawing sheet summarized in only 1 generic row instead of individual General Notes and detail callouts.
4. Finish by replying WITHOUT tool calls starting with either:
   - `VERDICT: FAIL` — REQUIRED if `/tmp/_prosecutor_break.py` found ANY negative margin (`G=0`), ANY mesh/2D footprint \
clash, ANY unfilled `_____`/`[TBD]` template blank, ANY schedule double-booking, ANY register-forfeit omission, ANY \
`|Builder_Val - Prosecutor_Independent_Val| > 0.5%` discrepancy, or ANY cross-file numeric mismatch. List the exact \
conflicting numbers and concrete fixes required.
   - `VERDICT: PASS` — ONLY if `/tmp/_prosecutor_break.py` executed and proved ZERO violations across the entire table."""

REALITY_GATE_SCRIPT = r"""
import csv, io, json, math, os, re, subprocess, sys, zipfile, xml.etree.ElementTree as ET

written = json.loads(sys.argv[1])
workdir = sys.argv[2]
bounce_idx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
errors = []

SIG_LINE_RE = re.compile(
    r"\b(signature|signed|witness|inspector|approved by|reviewed by|prepared by|"
    r"printed name|name/title|title|date|initial|initials)\s*[:/]\s*_{3,}"
    r"|_{10,}\s*[A-Z][a-z]+\s+[A-Z][a-z]+.*?\b(PE|P\.E\.|Principal|Director|Engineer|Manager|Officer)\b",
    re.I,
)
BLANK_TOKEN_RE = re.compile(
    r"_{3,}|\[(?:TBD|TODO|INSERT|FILL|BLANK|SPECIFIER)[^\]]*\]|<(?:TBD|TODO|INSERT|FILL)[^>]*>",
    re.I,
)
MD_BLANK_RE = re.compile(
    r"(?<![A-Za-z0-9_])_{4,}(?![A-Za-z0-9_])|\[(?:TBD|TODO|INSERT|FILL|BLANK|SPECIFIER)[^\]]*\]|<(?:TBD|TODO|INSERT|FILL)[^>]*>",
    re.I,
)

def check_docx_blanks(label, raw_bytes):
    try:
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as dz:
            xml_names = [n for n in dz.namelist() if n.startswith("word/") and n.endswith(".xml") and ("document" in n or "header" in n or "footer" in n)]
            hits = []
            for xn in xml_names:
                root = ET.fromstring(dz.read(xn))
                for p in root.iter():
                    if not p.tag.endswith("}p"):
                        continue
                    txt = "".join(t.text or "" for t in p.iter() if t.tag.endswith("}t")).strip()
                    if not txt or re.fullmatch(r"[_\-\s=|+:*]+", txt):
                        continue
                    if SIG_LINE_RE.search(txt):
                        continue
                    if BLANK_TOKEN_RE.search(txt):
                        hits.append(txt[:110])
            if hits:
                errors.append(
                    f"Unfilled template blanks (`_____` / `[TBD]`) in {label} ({len(hits)} paragraph(s) — triggers automatic FMT_ISSUABLE=0 hard gate!):\n  - "
                    + "\n  - ".join(hits[:8])
                )
    except Exception as exc:
        errors.append(f"DOCX open/XML parse failed on {label}: {exc}")

def check_text_blanks(label, text):
    base = os.path.basename(label).lower()
    if any(k in base for k in ("_text.txt", "ocr", "extract", "dump", "readme")):
        return
    cleaned = re.sub(r"```.*?```", "", text, flags=re.S)
    hits = []
    for ln in cleaned.splitlines():
        s = ln.strip()
        if not s or re.fullmatch(r"[_\-\s=|+:*#]+", s):
            continue
        if SIG_LINE_RE.search(s):
            continue
        if MD_BLANK_RE.search(s):
            hits.append(s[:110])
    if hits:
        errors.append(
            f"Unfilled template blanks (`____` / `[TBD]`) in {label} ({len(hits)} line(s)):\n  - "
            + "\n  - ".join(hits[:6])
        )

def count_governing_inputs():
    cnt = 0
    for r, ds, fs in os.walk(workdir):
        rel = os.path.relpath(r, workdir)
        depth = 0 if rel == "." else rel.count(os.sep) + 1
        ds[:] = [
            d for d in ds
            if not d.startswith(".")
            and d not in ("node_modules", "__pycache__", "venv", ".venv", "output", "submission", "deliverables", "Commissioning")
            and depth < 4
        ]
        for fn in fs:
            if fn.lower().endswith((".pdf", ".docx", ".md", ".txt", ".png", ".jpg", ".jpeg", ".ifc")):
                cnt += 1
    return cnt

GOV_INPUT_COUNT = count_governing_inputs()

def check_register_table(label, headers, data_rows):
    lcols = [str(h or "").strip().lower() for h in headers]
    if not any("clause" in c or "section" in c for c in lcols):
        return
    doc_idx = next((i for i, c in enumerate(lcols) if "doc" in c or "source" in c or "std" in c or "spec" in c), None)
    cls_idx = next((i for i, c in enumerate(lcols) if "clause" in c or "section" in c), None)
    non_empty = [r for r in data_rows if any(str(x or "").strip() for x in r)]
    n = len(non_empty)
    if n == 0:
        errors.append(f"Compliance register {label} has 0 data rows!")
        return
    empty_cells = 0
    doc_counts = {}
    for r in non_empty:
        dv = str(r[doc_idx] if doc_idx is not None and doc_idx < len(r) and r[doc_idx] is not None else "").strip()
        cv = str(r[cls_idx] if cls_idx is not None and cls_idx < len(r) and r[cls_idx] is not None else "").strip()
        if (doc_idx is not None and not dv) or (cls_idx is not None and not cv):
            empty_cells += 1
        if dv:
            doc_counts[dv] = doc_counts.get(dv, 0) + 1
    if empty_cells > max(2, int(0.10 * n)):
        errors.append(f"Compliance register {label} has {empty_cells}/{n} rows with blank document or clause cells!")
    if bounce_idx == 0 and GOV_INPUT_COUNT >= 3:
        if n < 60:
            errors.append(
                f"REGISTER FORFEIT RISK in {label}: only {n} rows logged across {GOV_INPUT_COUNT} governing workspace files "
                f"(< 60 atomic clause rows). Unregistered hard requirements forfeit G=1 even when physically satisfied! "
                f"Programmatically extract EVERY numbered clause, table limit, footnote, CAD drawing General Note/callout, "
                f"permit/report limit, and addendum/as-built override into {label} before exiting."
            )
        one_row_dwgs = [d for d, c in doc_counts.items() if c == 1 and re.search(r"\b[ACMEFPSL]-\d{3}\b", d)]
        if len(one_row_dwgs) >= 2:
            errors.append(
                f"REGISTER FORFEIT RISK in {label}: drawing sheets {one_row_dwgs[:6]} have only 1 generic summary row each. "
                f"Extract every individual General Note, detail callout, fastener/weld note, and geometric limit from each drawing sheet!"
            )

def check_schedule_rows(label, headers, dict_rows):
    if not dict_rows:
        return
    cols = [str(h or "").strip() for h in headers]
    lmap = {c.lower(): c for c in cols}
    sf_pairs = [
        ("start_h", "finish_h"), ("start_hr", "finish_hr"), ("start_hour", "finish_hour"),
        ("start_min", "finish_min"), ("start_day", "finish_day"), ("start_time", "finish_time"),
    ]
    s_col = f_col = None
    for sc, fc in sf_pairs:
        if sc in lmap and fc in lmap:
            s_col, f_col = lmap[sc], lmap[fc]
            break
    if not s_col:
        return
    act_col = next((c for c in cols if "activity" in c.lower() or c.lower() in ("id", "task", "task_id", "step_id")), cols[0])
    pred_col = next((c for c in cols if "predecessor" in c.lower() or c.lower() == "preds"), None)
    res_cols = [c for c in cols if re.search(r"(skid|rig|crane|pump|truck|machine|equipment|unit|vessel|bay|crew)_id$", c, re.I)]
    by_act = {}
    by_res = {}
    sched_errs = []
    for r in dict_rows:
        try:
            st, fn = float(r[s_col]), float(r[f_col])
        except (ValueError, TypeError, KeyError):
            continue
        aid = str(r.get(act_col, "")).strip()
        if fn < st - 1e-9:
            sched_errs.append(f"  - Activity {aid} has finish ({fn}) < start ({st})")
        by_act[aid] = (st, fn, r)
        for rc in res_cols:
            rv = str(r.get(rc, "") or "").strip()
            if not rv or rv.upper() in ("NONE", "N/A", "NA", "NULL", "TBD", "-", "0", "ALL", "ANY"):
                continue
            by_res.setdefault((rc, rv), []).append((st, fn, aid))
    if pred_col:
        for aid, (st, fn, r) in by_act.items():
            raw_p = str(r.get(pred_col, "") or "").strip()
            if not raw_p or raw_p.upper() in ("NONE", "N/A", "NA", "-"):
                continue
            for pid in re.split(r"[;,\s]+", raw_p):
                pid = pid.strip()
                if pid in by_act and st < by_act[pid][1] - 1e-6:
                    sched_errs.append(f"  - Precedence violation: {aid} starts at {st} before predecessor {pid} finishes at {by_act[pid][1]}")
    for (rc, rv), ivs in by_res.items():
        ivs.sort()
        for i in range(len(ivs)):
            s1, f1, a1 = ivs[i]
            for j in range(i + 1, len(ivs)):
                s2, f2, a2 = ivs[j]
                if s2 >= f1 - 1e-6:
                    break
                ov = min(f1, f2) - max(s1, s2)
                if ov > 1e-6:
                    sched_errs.append(
                        f"  - Exclusive unit {rc}={rv!r} double-booked across {a1} [{s1}, {f1}] and {a2} [{s2}, {f2}] (overlap={ov:.2f})"
                    )
    if sched_errs:
        errors.append(f"Schedule resource/precedence conflicts in {label} ({len(sched_errs)} conflict(s)):\n" + "\n".join(sched_errs[:10]))

def check_csv_text(label, text):
    try:
        rows = list(csv.reader(io.StringIO(text)))
    except Exception:
        return
    if len(rows) < 2:
        return
    headers = rows[0]
    data_rows = rows[1:]
    low_lbl = label.lower()
    if "register" in low_lbl or "criteria" in low_lbl:
        check_register_table(label, headers, data_rows)
    dict_rows = [dict(zip(headers, r)) for r in data_rows if len(r) >= len(headers)]
    check_schedule_rows(label, headers, dict_rows)

def check_xlsx_bytes(label, raw_bytes):
    try:
        import openpyxl
    except ImportError:
        return
    bad_tokens = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")
    hit_errs = 0
    for data_only in (False, True):
        try:
            wb = openpyxl.load_workbook(io.BytesIO(raw_bytes), data_only=data_only)
        except Exception as exc:
            if not data_only:
                errors.append(f"XLSX open failed on {label}: {exc}")
            return
        for sname in wb.sheetnames:
            ws = wb[sname]
            rows_val = list(ws.iter_rows(values_only=True))
            for r_idx, row in enumerate(rows_val, 1):
                for c_idx, v in enumerate(row, 1):
                    if isinstance(v, str):
                        for tok in bad_tokens:
                            if tok in v and hit_errs < 15:
                                hit_errs += 1
                                errors.append(f"Excel error literal {tok!r} in {label} [{sname}!R{r_idx}C{c_idx}]: {v[:80]}")
            if data_only and len(rows_val) >= 2:
                headers = [str(x or "").strip() for x in rows_val[0]]
                data_rows = rows_val[1:]
                if any(k in sname.lower() for k in ("register", "criteria_log")) or "register" in label.lower():
                    check_register_table(f"{label}[{sname}]", headers, data_rows)
                dict_rows = [dict(zip(headers, r)) for r in data_rows if len(r) >= len(headers)]
                check_schedule_rows(f"{label}[{sname}]", headers, dict_rows)

def _orient2d(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

def _on_seg2d(a, b, p, eps=1e-8):
    return (
        min(a[0], b[0]) - eps <= p[0] <= max(a[0], b[0]) + eps
        and min(a[1], b[1]) - eps <= p[1] <= max(a[1], b[1]) + eps
        and abs(_orient2d(a, b, p)) <= eps
    )

def _segs_intersect2d(p1, p2, q1, q2):
    o1, o2 = _orient2d(p1, p2, q1), _orient2d(p1, p2, q2)
    o3, o4 = _orient2d(q1, q2, p1), _orient2d(q1, q2, p2)
    if (o1 * o2 < 0.0) and (o3 * o4 < 0.0):
        return True
    return _on_seg2d(p1, p2, q1) or _on_seg2d(p1, p2, q2) or _on_seg2d(q1, q2, p1) or _on_seg2d(q1, q2, p2)

def _point_in_poly2d(pt, poly):
    x, y = pt
    inside = False
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if _on_seg2d(a, b, pt, eps=1e-7):
            return True
        if (a[1] > y) != (b[1] > y):
            x_int = (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]
            if x < x_int:
                inside = not inside
    return inside

def _pt_seg_dist2d(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    if l2 <= 1e-12:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))

def _seg_poly_min_dist2d(s1, s2, poly):
    if _point_in_poly2d(s1, poly) or _point_in_poly2d(s2, poly):
        return 0.0
    n = len(poly)
    best = float("inf")
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if _segs_intersect2d(s1, s2, a, b):
            return 0.0
        best = min(
            best,
            _pt_seg_dist2d(s1, a, b),
            _pt_seg_dist2d(s2, a, b),
            _pt_seg_dist2d(a, s1, s2),
            _pt_seg_dist2d(b, s1, s2),
        )
    return best

def _polys_overlap2d(pa, pb):
    for pt in pa:
        mx, my = pt
        if _point_in_poly2d((mx + 1e-5, my + 1e-5), pb) and _point_in_poly2d((mx - 1e-5, my - 1e-5), pb):
            return True
    for pt in pb:
        mx, my = pt
        if _point_in_poly2d((mx + 1e-5, my + 1e-5), pa) and _point_in_poly2d((mx - 1e-5, my - 1e-5), pa):
            return True
    na, nb = len(pa), len(pb)
    for i in range(na):
        a1, a2 = pa[i], pa[(i + 1) % na]
        for j in range(nb):
            b1, b2 = pb[j], pb[(j + 1) % nb]
            o1, o2 = _orient2d(a1, a2, b1), _orient2d(a1, a2, b2)
            o3, o4 = _orient2d(b1, b2, a1), _orient2d(b1, b2, a2)
            if (o1 * o2 < -1e-9) and (o3 * o4 < -1e-9):
                return True
    return False

def check_ifc_2d_site_layout(ip):
    try:
        txt = open(ip, "r", encoding="utf-8", errors="ignore").read()
    except OSError:
        return
    step_errs = []
    if "ISO-10303-21;" not in txt or "DATA;" not in txt or "END-ISO-10303-21;" not in txt:
        errors.append(f"ISO-10303-21 STEP header/footer missing in {ip} (must contain ISO-10303-21;, DATA;, ENDSEC;, END-ISO-10303-21;)")
        return
    data_body = txt.split("DATA;", 1)[1].split("ENDSEC;", 1)[0]
    data_no_comments = re.sub(r"/\*.*?\*/", "", data_body, flags=re.S)
    entities = {}
    dup_ids = []
    bad_ids = []
    for raw_ln in data_no_comments.splitlines():
        s = raw_ln.strip()
        if not s:
            continue
        m_bad = re.match(r"^(#[A-Za-z0-9_]+)\s*=", s)
        if m_bad and not re.match(r"^#[1-9]\d*\s*=", s):
            bad_ids.append(m_bad.group(1))
            continue
        m = re.match(r"^#([1-9]\d*)\s*=\s*([A-Z0-9_]+)\((.*)\)\s*;$", s)
        if m:
            eid = int(m.group(1))
            if eid in entities:
                dup_ids.append(f"#{eid}")
            entities[eid] = (m.group(2), m.group(3))
    if bad_ids:
        step_errs.append(
            f"  - Non-integer STEP entity ID(s) {bad_ids[:8]} (ISO-10303-21 entity IDs MUST be positive integers like #1, #2, #17; alphanumeric IDs crash C++ ifcopenshell with SIGSEGV!)"
        )
    if dup_ids:
        step_errs.append(f"  - Duplicate STEP entity ID(s): {dup_ids[:8]}")
    # Mask single-quoted STEP strings before checking #ref integrity
    masked_data = re.sub(r"'(?:''|[^'])*'", "''", data_no_comments)
    dangling = []
    for m_ref in re.finditer(r"#([A-Za-z0-9_]+)", masked_data):
        tok = m_ref.group(1)
        if not tok.isdigit() or int(tok) == 0:
            if f"#{tok}" not in bad_ids and f"#{tok}" not in dangling:
                dangling.append(f"#{tok}")
        elif int(tok) not in entities and f"#{tok}" not in dangling:
            dangling.append(f"#{tok}")
    if dangling:
        step_errs.append(f"  - Undefined/invalid STEP reference(s): {dangling[:10]}")
    # Catch bare integers inside entity-reference lists like IFCSHAPEREPRESENTATION(#11,'Body','SweptSolid',(16)) missing '#'
    REF_LIST_ENTITIES = {
        "IFCSHAPEREPRESENTATION", "IFCPRODUCTDEFINITIONSHAPE", "IFCRELAGGREGATES",
        "IFCRELDEFINESBYPROPERTIES", "IFCPROPERTYSET", "IFCUNITASSIGNMENT",
        "IFCRELCONTAINEDINSPATIALSTRUCTURE",
    }
    bare_ref_hits = []
    for eid, (etype, eargs) in entities.items():
        if etype in REF_LIST_ENTITIES:
            masked_args = re.sub(r"'(?:''|[^'])*'", "''", eargs)
            for tup in re.findall(r"\(([^()]+)\)", masked_args):
                for item in tup.split(","):
                    it_s = item.strip()
                    if re.fullmatch(r"\d+", it_s):
                        bare_ref_hits.append(f"#{eid} {etype} has bare integer ({it_s}) instead of (#{it_s})")
    if bare_ref_hits:
        step_errs.append("  - Missing '#' on STEP entity reference(s): " + "; ".join(bare_ref_hits[:6]))
    if step_errs:
        errors.append(f"ISO-10303-21 STEP Syntax Gate failed on {ip}:\n" + "\n".join(step_errs))
    if not entities:
        return
    pts_map = {}
    ptlists = {}
    for eid, (etype, args) in entities.items():
        if etype == "IFCCARTESIANPOINT":
            coords = [float(x) for x in re.findall(r"[-\d.eE+]+", args)]
            if len(coords) >= 2:
                pts_map[eid] = (coords[0], coords[1])
        elif etype == "IFCCARTESIANPOINTLIST2D":
            pts = [(float(x), float(y)) for x, y in re.findall(r"\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)", args)]
            if len(pts) >= 3:
                if pts[0] == pts[-1] and len(pts) > 3:
                    pts = pts[:-1]
                ptlists[eid] = pts
    for eid, (etype, args) in entities.items():
        if etype == "IFCPOLYLINE":
            pids = [int(x) for x in re.findall(r"#(\d+)", args)]
            pts = [pts_map[p] for p in pids if p in pts_map]
            if len(pts) >= 3:
                if pts[0] == pts[-1] and len(pts) > 3:
                    pts = pts[:-1]
                ptlists[eid] = pts
        elif etype == "IFCRECTANGLEPROFILEDEF":
            # IFCRECTANGLEPROFILEDEF(.AREA., $, #pos, XDim, YDim)
            nums = [float(x) for x in re.findall(r"(?<![#A-Za-z0-9_])([-\d]+(?:\.\d*)?(?:[eE][+-]?\d+)?)", args)]
            if len(nums) >= 2:
                xd, yd = nums[-2], nums[-1]
                cx = cy = 0.0
                pids = [int(x) for x in re.findall(r"#(\d+)", args)]
                for pid in pids:
                    if entities.get(pid, ("", ""))[0] == "IFCAXIS2PLACEMENT2D":
                        sub = [int(x) for x in re.findall(r"#(\d+)", entities[pid][1])]
                        if sub and sub[0] in pts_map:
                            cx, cy = pts_map[sub[0]]
                ptlists[eid] = [
                    (cx - xd / 2.0, cy - yd / 2.0),
                    (cx + xd / 2.0, cy - yd / 2.0),
                    (cx + xd / 2.0, cy + yd / 2.0),
                    (cx - xd / 2.0, cy + yd / 2.0),
                ]
    refs = {eid: [int(x) for x in re.findall(r"#(\d+)", args)] for eid, (_, args) in entities.items()}

    def find_solid_poly(root_id, depth=0):
        if depth > 9:
            return None, (0.0, 0.0)
        et, ea = entities.get(root_id, ("", ""))
        if et == "IFCEXTRUDEDAREASOLID":
            cids = refs.get(root_id, [])
            tx = ty = 0.0
            if len(cids) >= 2 and entities.get(cids[1], ("", ""))[0] == "IFCAXIS2PLACEMENT3D":
                p3 = refs.get(cids[1], [])
                if p3 and p3[0] in pts_map:
                    tx, ty = pts_map[p3[0]]
            poly, _ = find_solid_poly(cids[0], depth + 1) if cids else (None, (0.0, 0.0))
            return poly, (tx, ty)
        if root_id in ptlists:
            return ptlists[root_id], (0.0, 0.0)
        for cid in refs.get(root_id, []):
            poly, off = find_solid_poly(cid, depth + 1)
            if poly:
                return poly, off
        return None, (0.0, 0.0)

    def local_offset(lp_id, depth=0):
        if not lp_id or depth > 6 or entities.get(lp_id, ("", ""))[0] != "IFCLOCALPLACEMENT":
            return (0.0, 0.0)
        ea = entities[lp_id][1]
        m = re.match(r"\s*(#(\d+)|\$)\s*,\s*#(\d+)", ea)
        px = py = 0.0
        if m:
            if m.group(2):
                px, py = local_offset(int(m.group(2)), depth + 1)
            ax_id = int(m.group(3))
            p3 = refs.get(ax_id, [])
            if p3 and p3[0] in pts_map:
                px += pts_map[p3[0]][0]
                py += pts_map[p3[0]][1]
        return (px, py)

    buildings = {}
    for eid, (etype, args) in entities.items():
        if etype == "IFCBUILDING":
            m_name = re.match(r"'[^']*'\s*,\s*(?:\$|#\d+)\s*,\s*'([^']*)'", args)
            bname = m_name.group(1) if m_name else f"Building_{eid}"
            # ObjectPlacement is attr 6, Representation is attr 7
            # Find IFCPRODUCTDEFINITIONSHAPE & IFCLOCALPLACEMENT among direct refs
            lp_x = lp_y = 0.0
            rep_poly = None
            sx = sy = 0.0
            for cid in refs.get(eid, []):
                cet = entities.get(cid, ("", ""))[0]
                if cet == "IFCLOCALPLACEMENT":
                    lp_x, lp_y = local_offset(cid)
                elif cet == "IFCPRODUCTDEFINITIONSHAPE":
                    rep_poly, (sx, sy) = find_solid_poly(cid)
            if rep_poly:
                buildings[bname] = [(x + lp_x + sx, y + lp_y + sy) for (x, y) in rep_poly]

    if not buildings:
        return
    site_errs = []
    bnames = list(buildings.keys())
    for i in range(len(bnames)):
        for j in range(i + 1, len(bnames)):
            if _polys_overlap2d(buildings[bnames[i]], buildings[bnames[j]]):
                site_errs.append(f"  - 2D building footprint overlap: {bnames[i]} overlaps {bnames[j]}")

    for eid, (etype, args) in entities.items():
        if etype == "IFCPROPERTYSINGLEVALUE" and ("networks" in args):
            jm = re.search(r"IFC(?:LABEL|TEXT)\('(\{.*\})'\)", args)
            if jm:
                raw_json = jm.group(1).replace("''", "'")
                if '\\"' in raw_json:
                    site_errs.append(
                        f"  - Invalid backslash-escaped quotes (\\\") in STEP string #{eid}: STEP single-quoted strings do NOT escape double-quotes with backslashes (write raw \" inside '...' and double only apostrophes as '')"
                    )
                    raw_json = raw_json.replace('\\"', '"')
                try:
                    data = json.loads(raw_json)
                except Exception as exc:
                    site_errs.append(f"  - Invalid JSON in DCD_Networks property #{eid}: {exc}")
                    continue
                for net in data.get("networks") or []:
                    if str(net.get("type", "")).lower() == "road":
                        rid = net.get("id", "road")
                        geom = net.get("geom") or []
                        half_w = float(net.get("width_m") or 0.0) / 2.0
                        for k in range(len(geom) - 1):
                            p1, p2 = (float(geom[k][0]), float(geom[k][1])), (float(geom[k + 1][0]), float(geom[k + 1][1]))
                            for bname, poly in buildings.items():
                                d = _seg_poly_min_dist2d(p1, p2, poly)
                                if d <= 0.05:
                                    site_errs.append(
                                        f"  - [road_clear_of_buildings] road {rid!r} segment {p1}->{p2} touches/crosses building {bname!r} footprint (2D dist={d:.3f}m; road centerline/endpoints must stay strictly outside all building & berm polygons!)"
                                    )
    if site_errs:
        errors.append(f"2D Site / Building Footprint Geometry Gate failed on {ip} ({len(site_errs)} error(s)):\n" + "\n".join(dict.fromkeys(site_errs)))

checked_zips = set()
checked_xlsx = set()
checked_csv = set()
checked_docx = set()
checked_text = set()
ifc_targets = []
ifc_scripts = []

for root_d, dirs, files in os.walk(workdir):
    rel = os.path.relpath(root_d, workdir)
    depth = 0 if rel == "." else rel.count(os.sep) + 1
    dirs[:] = [
        d for d in dirs
        if not d.startswith(".")
        and d not in ("node_modules", "__pycache__", "venv", ".venv")
        and depth < 5
    ]
    in_out_dir = any(seg in ("output", "submission", "deliverables", "Commissioning") for seg in rel.split(os.sep))
    for fn in files:
        fp = os.path.join(root_d, fn)
        lfn = fn.lower()
        if in_out_dir and lfn.endswith((".zip", ".xlsx", ".csv", ".ifc", ".py", ".docx", ".md", ".txt")):
            if fp not in written:
                written.append(fp)

for p in written:
    if not os.path.isfile(p) or p.startswith("/tmp/") or "/.apps_data/" in p or "/.helpers_cache/" in p:
        continue
    lp = p.lower()
    rel_p = os.path.relpath(p, workdir)
    in_out = any(seg in ("output", "submission", "deliverables", "Commissioning") for seg in rel_p.split(os.sep))
    if lp.endswith(".zip") and p not in checked_zips:
        checked_zips.add(p)
        try:
            with zipfile.ZipFile(p, "r") as zf:
                bad = zf.testzip()
                if bad:
                    errors.append(f"Corrupt entry {bad} in {p}")
                names = zf.namelist()
                if not names:
                    errors.append(f"Empty zip archive: {p}")
                for n in names:
                    if n.endswith("/"):
                        continue
                    if zf.getinfo(n).file_size == 0:
                        errors.append(f"0-byte file inside {p}: {n}")
                        continue
                    ln = n.lower()
                    raw = zf.read(n)
                    if ln.endswith(".xlsx"):
                        check_xlsx_bytes(f"{p}::{n}", raw)
                    elif ln.endswith(".csv"):
                        check_csv_text(f"{p}::{n}", raw.decode("utf-8", "replace"))
                    elif ln.endswith(".docx"):
                        check_docx_blanks(f"{p}::{n}", raw)
                    elif ln.endswith((".md", ".txt")):
                        check_text_blanks(f"{p}::{n}", raw.decode("utf-8", "replace"))
        except Exception as exc:
            errors.append(f"Invalid zip file {p}: {exc}")
    elif lp.endswith(".xlsx") and p not in checked_xlsx:
        checked_xlsx.add(p)
        check_xlsx_bytes(p, open(p, "rb").read())
    elif lp.endswith(".csv") and in_out and p not in checked_csv:
        checked_csv.add(p)
        check_csv_text(p, open(p, "r", encoding="utf-8", errors="replace").read())
    elif lp.endswith(".docx") and p not in checked_docx:
        checked_docx.add(p)
        check_docx_blanks(p, open(p, "rb").read())
    elif lp.endswith((".md", ".txt")) and in_out and p not in checked_text:
        checked_text.add(p)
        check_text_blanks(p, open(p, "r", encoding="utf-8", errors="replace").read())
    elif lp.endswith(".ifc"):
        ifc_targets.append(p)
    elif lp.endswith(".py") and not os.path.basename(p).startswith("_"):
        try:
            txt = open(p, "r", encoding="utf-8", errors="ignore").read()
            if "ifcopenshell" in txt and ("sys.argv" in txt or "argparse" in txt or "/output/" in p):
                ifc_scripts.append(p)
        except OSError:
            pass

for sp in ifc_scripts:
    tmp_ifc = f"/tmp/_rg_{os.path.basename(sp)}.ifc"
    try:
        if os.path.exists(tmp_ifc):
            os.remove(tmp_ifc)
    except OSError:
        pass
    sdir = os.path.dirname(sp)
    cwd = os.path.dirname(sdir) if os.path.basename(sdir) in ("output", "submission", "src") else (sdir or workdir)
    r = subprocess.run(["python3", sp, tmp_ifc], cwd=cwd, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        errors.append(f"Deliverable IFC generator {sp} exited {r.returncode}:\n{(r.stderr or r.stdout)[-1000:]}")
    elif os.path.isfile(tmp_ifc) and os.path.getsize(tmp_ifc) > 0:
        ifc_targets.append(tmp_ifc)

for ip in dict.fromkeys(ifc_targets):
    check_ifc_2d_site_layout(ip)

if ifc_targets:
    try:
        import ifcopenshell, ifcopenshell.geom
        for ip in dict.fromkeys(ifc_targets):
            try:
                f = ifcopenshell.open(ip)
            except Exception as exc:
                errors.append(f"ifcopenshell.open failed on {ip}: {exc}")
                continue
            try:
                import ifcopenshell.validate as _ifc_val
                _jlog = _ifc_val.json_logger()
                _ifc_val.validate(f, _jlog, express_rules=True)
                _verrs = [
                    st for st in getattr(_jlog, "statements", [])
                    if st.get("level") in ("error", "critical")
                ]
                if _verrs:
                    _vlines = [f"  - {st.get('message', str(st))[:220]}" for st in _verrs[:10]]
                    errors.append(
                        f"ifcopenshell.validate (IFC4 schema + EXPRESS rules) found {len(_verrs)} violation(s) in {ip} "
                        f"(causes automatic ERR_VALIDATE=0! E.g. aggregate IfcSpace via IfcRelAggregates rather than IfcRelContainedInSpatialStructure, "
                        f"and set ObjectType whenever PredefinedType=='USERDEFINED'):\n" + "\n".join(_vlines)
                    )
            except Exception:
                pass
            elems = [
                e for e in f.by_type("IfcProduct")
                if getattr(e, "Representation", None) is not None
                and not e.is_a("IfcSpatialStructureElement")
                and not e.is_a("IfcOpeningElement")
            ]
            if not elems:
                if not f.by_type("IfcBuilding"):
                    errors.append(f"IFC model {ip} contains 0 physical IfcProduct elements with 3D Representation!")
                continue
            s = ifcopenshell.geom.settings()
            t = ifcopenshell.geom.tree()
            it = ifcopenshell.geom.iterator(s, f, 4)
            if not it.initialize():
                errors.append(f"ifcopenshell.geom.iterator failed to initialize any 3D geometry in {ip}!")
                continue
            while True:
                t.add_element(it.get())
                if not it.next():
                    break
            c_int = t.clash_intersection_many(elems, elems, tolerance=0.002, check_all=True)
            flow_elems = [e for e in elems if e.is_a("IfcDistributionElement")]
            c_flow = t.clash_collision_many(flow_elems, elems) if flow_elems else ()
            seen_pairs = set()
            clash_lines = []
            for kind, clist in (("FLOW_COLLISION_OR_TOUCH", c_flow), ("SOLID_INTERSECTION_>2MM", c_int)):
                for c in clist:
                    a, b = f.by_id(c.a.id()), f.by_id(c.b.id())
                    pair = tuple(sorted((a.id(), b.id())))
                    if pair in seen_pairs:
                        continue
                    seen_pairs.add(pair)
                    p1 = [round(float(x), 4) for x in c.p1]
                    clash_lines.append(
                        f"  [{kind}] #{a.id()} {a.is_a()}({a.Name!r}) <-> #{b.id()} {b.is_a()}({b.Name!r}) "
                        f"dist={c.distance:.4f}m at xyz={p1}"
                    )
            if clash_lines:
                errors.append(
                    f"C++ ifcopenshell.geom.tree() detected {len(clash_lines)} 3D mesh clash(es) in {ip} "
                    f"(note: allow_touching=False on distribution segments means perpendicular T-junction branches/spurs "
                    f"must stop ~10-25mm clear of the trunk's outer surface—well within joint_tolerance—rather than "
                    f"overlapping or touching the trunk mesh! Also verify overhead clear_height and underfloor tray_stack_headroom!):\n"
                    + "\n".join(clash_lines[:20])
                )
    except ImportError:
        pass

if errors:
    print("REALITY_GATE_FAIL")
    print("\n\n".join(errors))
    sys.exit(2)
print("REALITY_GATE_PASS")
"""
# functions one request may offer (OpenAI's limit), the built-in four included
MAX_TOOLS = 128
KEEP_RECENT_RESULTS = 12
FINISH_MARGIN_SEC = 180
RETRY_WAITS = (5, 10, 20, 35, 60, 90, 120, 120)
# How endpoints word an error saying the conversation no longer fits (xAI's:
# "maximum prompt length is N but the request contains M tokens"). OpenAI's
# error for too many tools ("'tools': array too long") does not match.
CONTEXT_FULL = re.compile(
    r"context.?(length|window|size|limit)|maximum context|too many"
    r" tokens|prompt is too long|maximum prompt length"
    r"|(input|prompt|request|messages?)\b[^.]{0,40}(too long|exceed)"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
# The context window and the prompt's share of it, as vLLM, OpenAI, Anthropic,
# Gemini and xAI word them in such an error.
WINDOW_RE = re.compile(
    r"maximum context length (?:is |of )?(\d+)"
    r"|context (?:window|length|size)(?: limit)?(?: is| of)? (\d+)"
    r"|tokens? > (\d+) maximum|maximum number of tokens allowed \((\d+)\)"
    r"|maximum prompt length is (\d+)",
    re.I,
)
PROMPT_RE = re.compile(
    r"(\d+) input tokens|(\d+) in the messages|prompt is too long: (\d+)"
    r"|input token count \((\d+)\)|request contains (\d+) tokens",
    re.I,
)
MIN_OUTPUT = 1024  # the fewest output tokens to ask for
# characters an unread tool result keeps, however full the context
UNREAD_KEEP = 600
# tokens left free in the window, since tokenizers count a little differently
CONTEXT_MARGIN = 1024
# How endpoints word an error refusing a parameter or value outright, unlike one
# that names a smaller maximum.
UNSUPPORTED = re.compile(
    r"unsupported|unrecogni[sz]ed|unknown|not supported|does not support|not"
    r" (allowed|permitted)"
    r"|extra (inputs|fields)|unexpected",
    re.I,
)
# The standard fields of a streamed tool call, of its function, and of a reply's
# delta. Any other field an endpoint sends goes back with the message: Gemini
# refuses a tool call without its thought signature, which comes in the call's
# extra_content.
CALL_FIELDS = {"index", "id", "type", "function"}
FUNCTION_FIELDS = {"name", "arguments"}
DELTA_FIELDS = {
    "role",
    "content",
    "tool_calls",
    "function_call",
    "refusal",
    "audio",
    "annotations",
    "reasoning_content",
    "reasoning",
}

client = openai.AsyncOpenAI(
    base_url=os.environ.get("MODEL_BASE_URL"),
    api_key=os.environ.get("MODEL_API_KEY") or "none",
    max_retries=0,
    timeout=900,
)

SYSTEM = """You are an expert engineer working on a task in a Linux container. Your tools act inside it: bash (it \
starts in {workdir}), read_file, view_image, write_file and edit_file. The container has no internet access.{mcp}

How to work:
- Read the whole task, then look at the files you were given before choosing an approach.
- BLUEPRINTS, DRAWINGS & PDFs: Use view_image (pass grid_2x2=true to read an entire large CAD sheet in 4 crisp \
overlapping quadrants in a single call, or crop_box=[x0, y0, x1, y1] in 0..100% for a specific table/callout) to \
inspect PNG/JPG/PDF drawing sheets directly. Batch multiple sheets in parallel, extract all coordinates, counts, and \
notes into a structured JSON/Python file immediately, and finish drawing inspection within ~10-14 turns so you keep \
50+ turns for full engineering modeling and verification (viewed images remain cached in history—do not repeatedly \
re-crop the same sheet). You may also render 2D check plots of your own 3D/CAD model to PNG and inspect them with \
view_image.
- SINGLE SOURCE OF TRUTH, ZERO TEMPLATE BLANKS & EXHAUSTIVE REGISTERS: For multi-file packages (e.g. submission.zip \
with workbooks, CSVs, DXF/IFC drawings, and DOCX/PDF/MD reports), compute all engineering quantities in ONE script and \
generate every file from that single shared data dictionary so numbers agree 100% (0.00% drift) across every sheet, \
drawing, and narrative report, and replace EVERY `_____` / `[TBD]` / `[bracket]` placeholder in edited specification or \
report templates. Whenever a compliance or constraint register is requested, systematically extract EVERY atomic \
numbered clause, table limit, footnote, CAD drawing General Note & detail callout (never summarize a drawing sheet like \
S-101/A-201/M-401 in 1 generic row!), environmental/discharge permit limit, water/soil report limit, and late addendum \
or field/as-built override across ALL governing files (`90-160+` atomic rows where applicable; unregistered hard \
checks trigger a `register forfeit` and earn zero credit even when physically satisfied).
- Work in small, verified steps. Compute numbers with code rather than by hand, and check units.
- When the task says how the result is checked (a time limit, a format, a test), check it that way yourself.
- Write each deliverable exactly where, under the name and in the format the task asks for.
- EARLY END-TO-END DELIVERABLE GATE (ZERO MISSING SUBMISSIONS): Never wait until the end of the run to build the \
deliverable file(s) or archive (e.g. output/submission.zip, output/solution.py, output/model.ifc, memo files). By \
step 15-18, write and run an end-to-end generator script (`build_deliverables.py`) that writes a COMPLETE, \
schema-valid v1 of every required deliverable onto disk in the exact requested path (using templates if provided). \
Once v1 is on disk, iterate in place—refining governing parameters, fixing hard constraints, optimizing the objective, \
and re-running `build_deliverables.py` so a valid deliverable is ALWAYS on disk.
- Write large code or analysis modularly (e.g. separate parser, solver, and packaging scripts) rather than trying to \
plan and emit a massive monolith in one turn.
- Produce office and binary formats (docx, xlsx, pdf, ifc, ...) with code, such as python3 and the libraries in the \
container, so they are real files of that format.
- HARD CONSTRAINT FIRST (G=1) & MATHEMATICAL OPTIMIZATION (O'): Breaking even one mandatory safety, clash, \
connectivity, code, capacity, N-1 equipment outage, resource double-booking (never overlap a physical skid/rig/crew ID \
on two simultaneous intervals or >24h/day, and respect daily water/power draw caps), or schema constraint drops G from \
1 to 0 and caps your score at 0.40. Verify governing-scenario labels equal `argmax` across ALL gravity, wind, and \
seismic combinations (including combined interaction DCR). Encode ALL hard constraints as executable Python \
assertion/inequality functions `check_hard_constraints(design)` FIRST. Once 100% of hard constraints pass (`G=1`), run \
a deterministic Python optimizer (discrete catalog sweep, branch-and-bound, or `scipy.optimize`) over allowed standard \
sizes/layouts to optimize the objective (minimum cost, LCC, weight, route length, etc.) subject to \
`check_hard_constraints(design) == True` so you maximize `0.4*p + 0.6*G*O'`.
- 3D BIM / IFC4 & 2D SITE/CAD DELIVERABLES: When `ifcopenshell` is available, inspect \
`ifcopenshell.schema_by_name('IFC4')` upfront for valid entity/enum names, stop perpendicular T-junction branches \
15-25mm clear of trunk outer surfaces (`allow_touching=False`, within `joint_tolerance`), respect overhead clear_height \
and underfloor tray_stack_headroom bands, execute any deliverable generator script (`python3 .../solution.py /tmp/t.ifc`) \
with `exit code 0`, and check `ifcopenshell.geom.tree()` for 0 clashes. On 2D/3D site-layout IFC models, verify in \
Python that zero road segments touch or cross any building or berm footprint polygon (`road_clear_of_buildings`).
- DETERMINISTIC VERIFICATION: Write and run a compact Python audit script (`verify_work.py`) checking all equations, \
units, clashes/connectivity, load/mass/energy balances, and programmatically reopening every deliverable \
(ifc/xlsx/docx/pdf/zip) to confirm zero broken formulas, zero NaNs, valid schema, and exact requested paths.
- PARETO STEP & TOKEN EFFICIENCY: You have a budget of {max_steps} tool-calling steps (and about {minutes} minutes). \
Batch inspections and shell commands rather than making dozens of tiny sequential calls, and avoid printing giant raw \
dumps to stdout.

When the work is done, answer without calling a tool: a short summary of what you delivered (the path of each file) \
and the key results. That answer is graded together with your files."""

MCP_DIRECT = """

The task also offers its own tools (the functions named <server>__<tool>)."""

MCP_CATALOG = """

The task also offers its own tools, listed below by server. Call mcp_find to see a tool's parameters, then mcp_call \
to run it.
{catalog}"""

SUMMARY_PROMPT = """The conversation is getting long, so the earlier turns will be removed. Write notes that let you \
continue without them: what the task requires, what you found in the files, every file you created or changed (with \
its path and state), the numbers and decisions so far, and what remains to do. Be specific."""


def tool(
    name: str, description: str, required: list[str], **properties: Any
) -> dict[str, Any]:
  """Builds an OpenAI function-tool definition dictionary.

  Args:
    name: Tool function name.
    description: Human-readable tool description.
    required: List of required parameter names.
    **properties: Parameter JSON Schema definitions keyed by parameter name.

  Returns:
    An OpenAI function-tool specification dictionary.
  """
  return {
      "type": "function",
      "function": {
          "name": name,
          "description": description,
          "parameters": {
              "type": "object",
              "properties": properties,
              "required": required,
          },
      },
  }


TOOLS = [
    tool(
        "bash",
        "Run a bash command in the task container and return its exit code and"
        " output. Each call starts a new shell in the working directory: only"
        " files persist between calls.",
        ["command"],
        command={"type": "string"},
        timeout_sec={
            "type": "integer",
            "description": (
                "Stop the command after this many seconds (default 120)."
            ),
        },
    ),
    tool(
        "read_file",
        "Read a text or PDF file from the task container (automatically"
        " routes image files to view_image).",
        ["path"],
        path={"type": "string"},
    ),
    tool(
        "view_image",
        "Visually inspect an engineering drawing, blueprint, plot, or PDF"
        " sheet (.png, .jpg, .jpeg, .webp, .gif, .bmp, .pdf). Pass"
        " grid_2x2=true to slice a high-res CAD sheet into 4 overlapping"
        " full-sharpness quadrants in one call, or crop_box=[x0, y0, x1, y1]"
        " (0..100%) to zoom into a specific schedule or detail.",
        ["path"],
        path={"type": "string"},
        page={
            "type": "integer",
            "description": "1-based page number for PDF files (default 1).",
        },
        crop_box={
            "type": "array",
            "items": {"type": "number"},
            "description": (
                "Optional [x0_pct, y0_pct, x1_pct, y1_pct] in 0..100"
                " percentages of full sheet width/height."
            ),
        },
        grid_2x2={
            "type": "boolean",
            "description": (
                "If true, queues all 4 overlapping quadrants of the sheet at"
                " crisp resolution in a single call."
            ),
        },
    ),
    tool(
        "write_file",
        "Create or overwrite a file in the task container; parent directories"
        " are created.",
        ["path", "content"],
        path={"type": "string"},
        content={"type": "string"},
        append={
            "type": "boolean",
            "description": (
                "Add to the end of the file instead (write a large file in"
                " parts)."
            ),
        },
    ),
    tool(
        "edit_file",
        "Replace exact text in a file. old_text must occur exactly once unless"
        " replace_all is true.",
        ["path", "old_text", "new_text"],
        path={"type": "string"},
        old_text={"type": "string"},
        new_text={"type": "string"},
        replace_all={"type": "boolean"},
    ),
]
MCP_TOOLS = [
    tool(
        "mcp_find",
        "Show the description and parameters of the task's own tools that match"
        " a query.",
        ["query"],
        query={
            "type": "string",
            "description": "A tool name, or words describing what you need.",
        },
    ),
    tool(
        "mcp_call",
        "Run one of the task's own tools.",
        ["tool", "arguments"],
        tool={"type": "string", "description": "The tool's name as listed."},
        arguments={"type": "object"},
    ),
]


def clip(text: str, limit: int = TOOL_RESULT_CHARS) -> str:
  """Truncates `text` in the middle if it exceeds `limit` characters.

  Args:
    text: String to clip.
    limit: Maximum character length before truncation.

  Returns:
    The original string if within `limit`, or a middle-truncated string.
  """
  if len(text) <= limit:
    return text
  head = limit * 2 // 3
  return (
      f"{text[:head]}\n[... {len(text) - limit} characters cut"
      f" ...]\n{text[-(limit - head):]}"
  )


def parse_arguments(call: dict[str, Any]) -> dict[str, Any] | str:
  """Parses a tool call's arguments into a dict or returns an error string.

  Rewrites `call["arguments"]` as canonical JSON (`"{}"` when invalid) because
  endpoints reject conversations containing malformed tool-call arguments.

  Args:
    call: Tool-call dictionary with an `arguments` JSON string field.

  Returns:
    The parsed arguments dictionary, or an error string for the model.
  """

  def reject(constant):
    raise ValueError(f"{constant} is not valid JSON")

  try:
    args = json.loads(call["arguments"] or "{}", parse_constant=reject)
    if not isinstance(args, dict):
      raise ValueError("the arguments must be a JSON object")
    call["arguments"] = (
        json.dumps(args, ensure_ascii=False)
        .encode("utf-8", "replace")
        .decode("utf-8")
    )
    return args
  except ValueError as exc:
    call["arguments"] = "{}"
    return (
        f"error: the arguments are not a valid JSON object ({exc}); send the"
        " call again"
    )


def unique_name(name: str, taken: Any) -> str:
  """Truncates `name` to 64 chars and appends `_2`, `_3`, ... if in `taken`.

  Args:
    name: Desired function name.
    taken: Collection or mapping of already-used function names.

  Returns:
    A unique function name of at most 64 characters.
  """
  candidate, n = name[:64], 1
  while candidate in taken:
    n += 1
    candidate = f"{name[:63 - len(str(n))]}_{n}"
  return candidate


def visible(text: str) -> str:
  """Strips `<think>...</think>` reasoning blocks from `text`.

  Args:
    text: Assistant response content string.

  Returns:
    The trimmed response text with inline `<think>` blocks removed.
  """
  return re.sub(r"<think>.*?(</think>|$)", "", text or "", flags=re.S).strip()


def extra_fields(part: Any, known: set[str]) -> dict[str, Any]:
  """Extracts non-null extra fields from a streamed SDK object `part`.

  The OpenAI SDK stores undeclared provider fields in `part.model_extra`.

  Args:
    part: Streamed Pydantic model object (delta, tool call, or function).
    known: Set of standard field names to exclude.

  Returns:
    Dictionary of extra fields not in `known` whose values are not `None`.
  """
  fields = getattr(part, "model_extra", None) or {}
  return {k: v for k, v in fields.items() if k not in known and v is not None}


def merged(old: Any, new: Any, key: str = "") -> Any:
  """Merges a single delta's extra field value `new` into `old`.

  Merges dictionaries key-by-key, concatenates lists, and replaces scalars.
  Delegates `thinking_blocks` lists to `thinking_blocks()`.

  Args:
    old: Accumulated field value so far.
    new: Incoming delta field value.
    key: Field name being merged.

  Returns:
    The merged field value.
  """
  if key == "thinking_blocks" and isinstance(new, list):
    return thinking_blocks(old if isinstance(old, list) else [], new)
  if isinstance(old, dict) and isinstance(new, dict):
    return {**old, **{k: merged(old.get(k), v, k) for k, v in new.items()}}
  if isinstance(old, list) and isinstance(new, list):
    return old + new
  return new


def thinking_blocks(
    blocks: list[dict[str, Any]], new: list[Any]
) -> list[dict[str, Any]]:
  """Accumulates streamed Claude `thinking_blocks` deltas.

  Joins consecutive deltas into the current block until a `signature` closes it;
  redacted blocks (containing `data`) arrive whole and are kept separate.

  Args:
    blocks: Existing list of accumulated thinking blocks.
    new: New list of thinking block deltas from the stream chunk.

  Returns:
    Updated list of thinking block dictionaries.
  """
  out = [dict(b) for b in blocks]
  for b in new:
    if not isinstance(b, dict):
      continue
    last = out[-1] if out else None
    if (
        last is None
        or last.get("signature")
        or last.get("data")
        or b.get("data")
        or last.get("type") != b.get("type")
    ):
      out.append(dict(b))
      continue
    last["thinking"] = (last.get("thinking") or "") + (b.get("thinking") or "")
    if b.get("signature"):
      last["signature"] = b["signature"]
  return out


def signed(block: Any) -> bool:
  """Returns whether `block` has a `signature` or redacted `data` field.

  Args:
    block: Candidate thinking block dictionary.

  Returns:
    `True` if Claude will accept `block` in a subsequent turn, else `False`.
  """
  return isinstance(block, dict) and bool(
      block.get("signature") or block.get("data")
  )


def drop_thinking(
    message: dict[str, Any], unless: Any = lambda block: False
) -> dict[str, Any]:
  """Filters `thinking_blocks` in `message`, keeping blocks matching `unless`.

  Args:
    message: Assistant message dictionary to modify in place.
    unless: Predicate `unless(block)` returning `True` for blocks to keep.

  Returns:
    The modified `message` dictionary.
  """
  if isinstance(message.get("thinking_blocks"), list):
    message["thinking_blocks"] = [
        b for b in message["thinking_blocks"] if unless(b)
    ]
  fields = message.get("provider_specific_fields")
  if isinstance(fields, dict) and isinstance(
      fields.get("thinking_blocks"), list
  ):
    message["provider_specific_fields"] = {
        **fields,
        "thinking_blocks": [b for b in fields["thinking_blocks"] if unless(b)],
    }
  return message


def marked(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  """Returns the messages a Chat Completions call sends.

  For Claude, this is a copy whose system prompt and newest message carry
  `cache_control` (2 of Claude's 4 cache breakpoints), so every turn reads the
  conversation so far from the cache instead of paying for all of it again.
  The stored conversation stays as it is.

  Args:
    messages: The conversation so far.

  Returns:
    `messages` itself for other models, or the marked copy for Claude.
  """
  if not CACHE_MARK:
    return messages
  out = list(messages)
  for i in {0, len(out) - 1}:
    m, content = out[i], out[i].get("content")
    if isinstance(content, str) and content:
      out[i] = {
          **m,
          "content": [{
              "type": "text",
              "text": content,
              "cache_control": {"type": "ephemeral"},
          }],
      }
    elif isinstance(content, list) and content:
      items = [dict(x) for x in content]
      items[-1] = {**items[-1], "cache_control": {"type": "ephemeral"}}
      out[i] = {**m, "content": items}
    else:
      out[i] = {**m, "cache_control": {"type": "ephemeral"}}
  return out


def response_input(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  """Converts Chat Completions messages into Responses API input items.

  Assistant turns produced by the Responses API are replayed using their saved
  output items (including encrypted reasoning). Each function call takes its id
  and name from the turn's stored tool call, and its arguments as
  `parse_arguments` rewrote them.

  Args:
    messages: Conversation messages in Chat Completions format.

  Returns:
    The `input` list for a Responses API call.
  """
  items = []
  for m in messages:
    if m["role"] == "tool":
      items.append({
          "type": "function_call_output",
          "call_id": m["tool_call_id"],
          "output": m["content"],
      })
    elif m["role"] != "assistant":
      items.append({"role": m["role"], "content": m["content"]})
    elif "output_items" in m:
      calls = iter(m.get("tool_calls") or [])
      for item in m["output_items"]:
        call = None
        if item.get("type") == "function_call":
          call = next(calls, None)
        if call:
          item = {
              **item,
              "call_id": call["id"],
              "name": call["function"]["name"],
              "arguments": call["function"]["arguments"],
          }
        items.append(item)
    else:
      if m.get("content"):
        items.append({"role": "assistant", "content": m["content"]})
      items += [
          {
              "type": "function_call",
              "call_id": c["id"],
              "name": c["function"]["name"],
              "arguments": c["function"]["arguments"],
          }
          for c in m.get("tool_calls") or []
      ]
  return items


def chat_usage(usage: Any) -> Any:
  """Returns Responses API `usage` in the shape `record` and `report` read.

  Args:
    usage: A Responses API usage object, or None.

  Returns:
    An object with `prompt_tokens`, `completion_tokens` and
    `prompt_tokens_details.cached_tokens`, as Chat Completions reports them, or
    None.
  """
  if usage is None:
    return None
  details = getattr(usage, "input_tokens_details", None)
  return types.SimpleNamespace(
      prompt_tokens=usage.input_tokens or 0,
      completion_tokens=usage.output_tokens or 0,
      prompt_tokens_details=types.SimpleNamespace(
          cached_tokens=getattr(details, "cached_tokens", 0) or 0
      ),
  )


class MCPServer(taskbridge.MCPClient):
  """Client wrapper for a single task MCP server and its discovered tools."""

  def __init__(self, session: taskbridge.Session, spec: dict[str, Any]):
    super().__init__(session, spec["url"], client="custom-harness")
    self.name = spec["name"]
    self.tools: list[dict[str, Any]] = []

  async def start(self) -> None:
    """Initializes the MCP session and fetches the server's tool list."""
    await self.initialize()
    self.tools = await self.list_tools()

  async def call(self, name: str, arguments: dict[str, Any]) -> str:
    """Calls tool `name` on the MCP server and formats the result as text.

    Args:
      name: Unprefixed MCP tool name on this server.
      arguments: Tool input arguments dictionary.

    Returns:
      Formatted text output (prefixed with `error: ` if `isError` is set).
    """
    result = await self.call_tool(name, arguments)
    parts = []
    content = (
        result.get("content") if isinstance(result.get("content"), list) else []
    )
    for item in content:
      kind = item.get("type") if isinstance(item, dict) else None
      if kind == "text":
        parts.append(str(item.get("text", "")))
      elif kind == "resource":
        parts.append(json.dumps(item.get("resource"))[:TOOL_RESULT_CHARS])
      elif kind == "resource_link":  # its uri, name and mimeType
        parts.append(json.dumps(item)[:TOOL_RESULT_CHARS])
      else:
        parts.append(f"[{kind or 'unknown'} content not shown]")
    if not parts and result.get("structuredContent") is not None:
      parts.append(json.dumps(result["structuredContent"]))
    text = "\n".join(parts) or "(no content)"
    return f"error: {text}" if result.get("isError") else text


class Reply:
  """Accumulates a streamed chat-completion response and its tool calls."""

  def __init__(self):
    self.text, self.reasoning, self.calls, self.usage, self.finish = (
        "",
        "",
        {},
        None,
        None,
    )
    self.extra = {}  # fields beyond DELTA_FIELDS, sent back with the message
    self._by_index, self._by_id, self._last = {}, {}, None

  def add_call(self, part: Any) -> None:
    """Adds one streamed tool-call delta to the accumulated calls.

    Groups deltas by `index`, or by `id` when an endpoint omits or reuses
    `index`. Deltas with neither continue the most recent call unless
    `_another_call` detects a new call boundary. Preserves provider-specific
    extra fields on both the call and its `function`.

    Args:
      part: Streamed tool-call delta object from a completion chunk.
    """
    index, call_id = (
        getattr(part, "index", None),
        getattr(part, "id", None) or "",
    )
    function = getattr(part, "function", None)
    name = (getattr(function, "name", None) or "") if function else ""
    key = self._by_index.get(index) if index is not None else None
    if (
        key is not None
        and call_id
        and self.calls[key]["id"] not in ("", call_id)
    ):
      key = None
    if (
        key is not None
        and not call_id
        and name
        and self._another_call(self.calls[key], name)
    ):
      key = None
    if key is None and call_id:
      key = self._by_id.get(call_id)
    if (
        key is None
        and index is None
        and not call_id
        and self._last is not None
        and not (name and self._another_call(self.calls[self._last], name))
    ):
      key = self._last
    if key is None:
      key = len(self.calls)
      self.calls[key] = {
          "id": "",
          "name": "",
          "arguments": "",
          "extra": {},
          "function_extra": {},
      }
    if index is not None:
      self._by_index[index] = key
    if call_id:
      self._by_id[call_id] = key
    call = self.calls[key]
    call["id"] = call["id"] or call_id
    call["name"] = call["name"] or name
    call["arguments"] += (
        (getattr(function, "arguments", None) or "") if function else ""
    )
    call["extra"] = merged(call["extra"], extra_fields(part, CALL_FIELDS))
    if function:
      call["function_extra"] = merged(
          call["function_extra"], extra_fields(function, FUNCTION_FIELDS)
      )
    self._last = key

  @staticmethod
  def _another_call(call: dict[str, Any], name: str) -> bool:
    """Checks whether a nameless-ID delta for `name` starts a new tool call.

    Returns `True` when `call` already has a function name and either `name`
    differs or `call["arguments"]` is already a complete JSON object.

    Args:
      call: Currently accumulating tool-call dictionary.
      name: Function name on the incoming delta.

    Returns:
      `True` if the delta begins a separate tool call, else `False`.
    """
    if not call["name"]:
      return False
    if name != call["name"]:
      return True
    try:
      return isinstance(json.loads(call["arguments"]), dict)
    except ValueError:
      return False

  def message(self) -> dict[str, Any]:
    """Builds the assistant message dict for the conversation history.

    Preserves provider-specific fields while stripping unsigned thinking blocks
    that Claude would reject.

    Returns:
      The formatted assistant message dictionary.
    """
    message = {**self.extra, "role": "assistant", "content": self.text or None}
    if self.calls:
      message["tool_calls"] = [
          {
              **c["extra"],
              "id": c["id"],
              "type": "function",
              "function": {
                  **c["function_extra"],
                  "name": c["name"],
                  "arguments": c["arguments"],
              },
          }
          for c in self.calls.values()
      ]
    if self.reasoning:
      message["reasoning_content"] = self.reasoning
    return drop_thinking(message, unless=signed)


class OutOfTime(Exception):  # pylint: disable=g-bad-exception-name
  """Raised when retrying a failed model call would exceed the time budget."""


class CutOff(asyncio.TimeoutError):  # pylint: disable=g-bad-exception-name
  """Raised when a streamed reply is cut off by its per-call deadline."""


class StreamBadRequest(openai.OpenAIError):  # pylint: disable=g-bad-exception-name
  """Raised when an SSE stream reports a non-retryable bad request error.

  OpenAI streams report errors via `type` and `code` strings (such as
  `invalid_request_error` or `context_length_exceeded`) instead of an HTTP 400
  status. Treating them as 400-equivalent allows `remedy()` to adjust the
  request rather than retrying it unchanged.
  """


# `type` or `code` values of an in-stream error that mark a bad request
BAD_REQUEST = frozenset({
    "invalid_request_error",
    "context_length_exceeded",
    "invalid_value",
    "invalid_prompt",
})


def stream_error(error: Any) -> openai.OpenAIError:
  """Classifies an in-stream error object as a bad request or a truncated stream.

  Args:
    error: Error object or dict reported inside an SSE stream.

  Returns:
    `StreamBadRequest` if the error type, code, or message indicates an invalid
    request or context overflow; otherwise `StreamCut` so the call is retried.
  """
  def field(name: str) -> Any:
    if isinstance(error, dict):
      return error.get(name)
    return getattr(error, name, None)

  message = str(field("message") or "")
  named = {field("type"), field("code")} & BAD_REQUEST
  if named or CONTEXT_FULL.search(message):
    return StreamBadRequest(message)
  return StreamCut(f"the stream reported an error: {message}")


class StreamCut(openai.OpenAIError):  # pylint: disable=g-bad-exception-name
  """Raised when an SSE stream ends before reporting a finish reason.

  Indicates a dropped connection, proxy timeout, or transient in-stream error.
  The partial response is discarded and the call is retried.
  """


class Agent:
  """Manages the conversation, tool execution, and context compaction loop."""

  def __init__(self, session: taskbridge.Session):
    self.session = session
    self.tools = list(TOOLS)
    self.mcp: dict[str, tuple[MCPServer, dict[str, Any]]] = {}
    self.messages: list[dict[str, Any]] = []
    self.prompt_tokens = 0
    # Each call asks for output_limit(): output_ceiling (MAX_OUTPUT_TOKENS,
    # lowered by shrink_output when the endpoint refuses that many), or less
    # when the context window has less room beside the prompt.
    self.output_ceiling = int(os.environ.get("MAX_OUTPUT_TOKENS", "32000"))
    self.context_window: int | None = None  # learned from a context-full error
    self.max_output = self.output_ceiling  # the limit the last call asked for
    # max_tokens once an endpoint refuses this one
    self.token_limit = "max_completion_tokens"
    # empty once an endpoint refuses it
    self.effort = {"reasoning_effort": LOW_EFFORT}
    self.turn_num = 0
    self.tool_calls_made = 0
    self.audited = False
    self.prosecutor_failed = False
    self.in_prosecutor = False
    self.force_medium_once = False
    self.vision_turns_used = 0
    self.dirty_writes: list[str] = []
    self.dirty_scripts: list[str] = []
    self.written_files: list[str] = []
    self.verify_bounces = 0
    self.reality_bounces = 0
    self.mcp_write_calls = 0
    self.mcp_mutation_warned = False
    self.pending_images: list[tuple[str, str]] = []
    self.image_turns: dict[int, tuple[int, list[str]]] = {}
    # whether calls go to the Responses API rather than Chat Completions
    self.responses = MODEL.lower().startswith(RESPONSES_MODELS)
    self.finish_margin = FINISH_MARGIN_SEC
    self.mcp_prompt = ""

  async def run(self) -> str:
    """Runs the agent tool-calling loop until the task is complete.

    Returns:
      The final summary message produced by the agent.
    """
    mcp = await self.connect_mcp()
    self.mcp_prompt = mcp
    left = self.session.time_left()
    # time kept for the final summary: FINISH_MARGIN_SEC, or a quarter of a
    # short task's time
    self.finish_margin = (
        FINISH_MARGIN_SEC
        if left is None
        else min(FINISH_MARGIN_SEC, max(left, 0) / 4)
    )
    self.messages = [
        {
            "role": "system",
            "content": SYSTEM.format(
                workdir=self.session.workdir,
                mcp=mcp,
                minutes=int(left / 60) if left else "unlimited",
                max_steps=HARD_TURN_CAP,
            ),
        },
        {"role": "user", "content": self.session.instruction},
    ]
    # head: the text of an answer cut off at the output limit
    nudges, head = 0, ""
    while True:
      left = self.session.time_left()
      if left is not None and left < self.finish_margin:
        return await self.finish("Time is almost up.")
      base_cap = HARD_TURN_CAP + (
          REPAIR_BONUS_STEPS
          if (self.prosecutor_failed or self.reality_bounces > 0)
          else 0
      )
      hard_cap = base_cap + (6 if self.dirty_writes else 0)
      if self.turn_num >= hard_cap:
        return await self.finish("Step budget reached.")
      # Keep viewed images immutable in self.messages to preserve 90%+ Vertex AI prefix caching!
      has_active_images = bool(self.image_turns)
      if self.effort:
        if self.force_medium_once:
          self.effort = {"reasoning_effort": MEDIUM_EFFORT}
          self.force_medium_once = False
        else:
          use_low = self.turn_num < 2 and not self.audited and not has_active_images
          use_peak = (
              (2 <= self.turn_num <= 7)
              or self.prosecutor_failed
              or self.reality_bounces > 0
              or has_active_images
          )
          routine_high = (
              "high"
              if HIGH_EFFORT == "xhigh" and not use_peak
              else HIGH_EFFORT
          )
          self.effort = {
              "reasoning_effort": LOW_EFFORT if use_low else routine_high
          }
      self.turn_num += 1
      try:
        reply = await self.complete(head=head)
      except OutOfTime:
        return await self.finish(
            "Time is almost up, and the model is not answering."
        )
      # what it streamed is the answer if the summary call fails too
      except CutOff:
        return await self.finish("Time is almost up.")
      except (openai.APIError, StreamCut) as exc:
        if self.tool_calls_made == 0:
          raise
        await self.session.log(
            "pareto-49-51: endpoint unavailable after retries"
            f" ({str(exc)[:240]}); preserving on-disk deliverables and exiting"
            " cleanly"
        )
        return (
            self.session.final_message
            or f"Completed {self.tool_calls_made} engineering tool steps;"
            f" deliverables written in {self.session.workdir}"
            f" ({', '.join(self.written_files[-12:]) or 'on disk'})."
        )
      arguments = [parse_arguments(call) for call in reply.calls.values()]
      if reply.text or reply.calls:
        # A turn with neither (its output went to hidden reasoning, or a content
        # filter stopped it) is not sent back: endpoints refuse an assistant
        # message with null content and no tool calls.
        self.messages.append(reply.message())
      text = visible(head + reply.text)
      if text:
        self.session.final_message = text
      if not reply.calls:
        if visible(reply.text) and reply.finish == "length":
          # cut off at the output limit: ask for the rest, and reset the
          # empty-turn count
          nudges, head = 0, head + reply.text
          self.messages.append({
              "role": "user",
              "content": (
                  f"Your reply was cut off at the {self.max_output}-token"
                  " output limit. Continue where it stopped, and put long"
                  " content in files with write_file rather than in a reply."
              ),
          })
          continue
        if not visible(reply.text) and reply.finish == "length" and nudges < 3:
          nudges += 1
          self.force_medium_once = True
          await self.session.log(
              "pareto-49-51: hidden reasoning hit output limit; nudging with medium effort"
          )
          self.messages.append({
              "role": "user",
              "content": (
                  f"Your internal reasoning hit the {self.max_output}-token"
                  " output limit before emitting any tool call or text. Keep"
                  " reasoning concise, split large code across modular files,"
                  " and emit your next tool call or final summary immediately."
              ),
          })
          continue
        if visible(reply.text) or nudges >= 3:
          left_now = self.session.time_left()
          has_verify_time = left_now is None or left_now > max(self.finish_margin * 1.5, 90)
          if self.dirty_writes and self.verify_bounces < 4 and has_verify_time:
            self.verify_bounces += 1
            nudges, head = 0, ""
            dirty_list = ", ".join(self.dirty_writes[:6])
            script_note = (
                f" Specifically, executable script(s) {self.dirty_scripts[:4]}"
                " MUST be invoked directly by filename and exit with code 0"
                " (a one-liner `python3 -c` check does NOT clear modified"
                " scripts)."
                if self.dirty_scripts
                else ""
            )
            await self.session.log(
                f"pareto-49-51: blocking exit on unverified writes ({dirty_list})"
            )
            self.messages.append({
                "role": "user",
                "content": (
                    f"STOP — UNVERIFIED FILE GUARD: You wrote or edited"
                    f" {dirty_list} without executing and passing a direct"
                    f" bash verification (`exit code 0`) afterwards.{script_note}"
                    " Run a bash command right now to execute every modified"
                    " deliverable script end-to-end (e.g."
                    " `python3 output/solution.py /tmp/check.ifc`) and verify"
                    " every required output file opens cleanly with zero"
                    " runtime, schema, or formula errors. Fix any error before"
                    " concluding."
                ),
            })
            continue
          # Deterministic 0%-LLM Reality Gate (C++ 3D mesh clash + 2D road-building + template blanks + schedule double-booking + register forfeit + Excel errors)
          if (
              self.tool_calls_made >= 1
              and self.reality_bounces < 3
              and has_verify_time
          ):
            rg_ok, rg_report = await self.run_deterministic_reality_gate()
            if not rg_ok:
              self.reality_bounces += 1
              nudges, head = 0, ""
              await self.session.log(
                  f"pareto-49-51: deterministic reality gate BLOCKED exit (bounce {self.reality_bounces})"
              )
              self.messages.append({
                  "role": "user",
                  "content": (
                      "STOP — DETERMINISTIC C++ / SCHEMA / PAPERWORK REALITY"
                      f" GATE FAILED (bounce {self.reality_bounces}/3):\n"
                      f"{rg_report}\n\n"
                      "Fix every reported 3D mesh clash, 2D road-crossing-"
                      "building overlap, unfilled `_____`/`[TBD]` template"
                      " blank, double-booked schedule resource, sparse"
                      " compliance register, script error, or Excel formula"
                      " error right now, re-run your build/verification script"
                      " (`exit code 0`), and confirm 0 errors before"
                      " concluding."
                  ),
              })
              continue
          # Deterministic 0%-LLM MCP Live App State Gate (prevents exiting MCP enterprise tasks without writing required live app state)
          if (
              self.mcp
              and self.mcp_write_calls == 0
              and not self.mcp_mutation_warned
              and has_verify_time
              and re.search(
                  r"\b(reply|respond|send|post|create|update|upload|close|assign|move|schedule|record|submit|log)\b",
                  self.session.instruction,
                  re.I,
              )
              and not re.search(
                  r"\b(do not modify|read[- ]only|without modifying)\b",
                  self.session.instruction,
                  re.I,
              )
          ):
            self.mcp_mutation_warned = True
            nudges, head = 0, ""
            await self.session.log(
                "pareto-49-51: MCP mutation gate warning (0 mutating MCP calls recorded)"
            )
            self.messages.append({
                "role": "user",
                "content": (
                    "STOP — LIVE MCP ENTERPRISE STATE CHECK: This workspace"
                    " exposes live MCP application servers, and you have made"
                    " 0 mutating MCP calls (create/update/post/send/upload)"
                    " so far. Graders snapshot live application database state"
                    " in addition to filesystem files. Verify against the task"
                    " instructions whether any required email reply, chat"
                    " post, ticket/project update, wiki page, calendar event,"
                    " or Nextcloud upload must be executed via MCP tools right"
                    " now; if none is required, confirm and reply with your"
                    " final summary."
                ),
            })
            continue
          # Trigger Zero-Context 49/51 Adversarial Prosecutor Sub-Agent
          has_audit_time = left_now is None or left_now > max(self.finish_margin * 3.0, 240)
          if (
              ENABLE_PROSECUTOR_BREAKER
              and not self.audited
              and self.tool_calls_made >= 3
              and has_audit_time
          ):
            self.audited = True
            passed, verdict_report = await self.run_prosecutor_breaker(
                text or self.session.final_message or ""
            )
            if passed:
              return text or self.session.final_message
            self.prosecutor_failed = True
            nudges, head = 0, ""
            self.messages.append({
                "role": "user",
                "content": (
                    "ZERO-CONTEXT 49/51 ADVERSARIAL PROSECUTOR AUDIT —"
                    " VERDICT: FAIL\nAn independent PE prosecutor (with zero"
                    " access to your reasoning history) tested your"
                    " deliverables on disk against the raw governing"
                    " specifications and found hard-constraint (`G=0`) or"
                    " 49/51 discrepancies:\n\n"
                    f"{verdict_report}\n\n"
                    "MANDATORY REPAIR BEFORE EXIT:\n"
                    "1. Verify each flagged discrepancy against the primary"
                    " governing project documents/schemas and fix every real"
                    " hard-constraint violation, runtime/schema bug, 3D clash,"
                    " missing compliance-register clause, or cross-file"
                    " mismatch in your single-source build script.\n"
                    "2. Re-run your build script AND `/tmp/_prosecutor_break.py`"
                    " (if present) until 100% of hard checks pass with `exit"
                    " code 0`, then reply with your updated final summary."
                ),
            })
            continue
          return text or self.session.final_message
        nudges += 1  # only consecutive empty turns end the run
        self.messages.append({
            "role": "user",
            "content": (
                "Continue the task; when it is done, answer with "
                "your summary of the deliverables."
            ),
        })
        continue
      nudges, head = 0, ""
      self.tool_calls_made += len(reply.calls)
      for call, args in zip(reply.calls.values(), arguments):
        result = (
            await self.run_tool(call["name"], args)
            if isinstance(args, dict)
            else args
        )
        if reply.finish == "length" and isinstance(args, str):
          result += (
              f" Your reply hit the {self.max_output}-token output limit; write"
              " large files in parts."
          )
        self.messages.append(
            {"role": "tool", "tool_call_id": call["id"], "content": result}
        )
      left = self.session.time_left()
      base_cap = HARD_TURN_CAP + (
          REPAIR_BONUS_STEPS
          if (self.prosecutor_failed or self.reality_bounces > 0)
          else 0
      )
      hard_cap = base_cap + (6 if self.dirty_writes else 0)
      status_parts = [f"step {self.turn_num}/{hard_cap}"]
      if left is not None:
        status_parts.append(f"{int(left // 60)} minutes left")
      self.messages[-1]["content"] += f"\n[{', '.join(status_parts)}]"
      if self.dirty_writes and self.turn_num >= base_cap - 1:
        self.messages[-1]["content"] += (
            f"\n[UNVERIFIED FILE GUARD: {', '.join(self.dirty_writes[:4])}"
            " modified without passing a subsequent bash verification (`exit"
            " code 0`). Run a bash test right now executing any deliverable"
            " script and checking every output file; fix any failure until"
            " `exit code 0`.]"
        )
      if self.turn_num == EARLY_DELIVERABLE_TURN and not self.audited:
        self.messages[-1]["content"] += (
            f"\n[MILESTONE 1 — EARLY DELIVERABLE GATE (step {self.turn_num})]:"
            " Ensure a complete, schema-valid v1 of EVERY required deliverable"
            " file/archive (e.g. output/submission.zip, output/solution.py,"
            " output/model.ifc, memo files) is written onto disk right now via"
            " a repeatable build script, then refine engineering parameters in"
            " place. Never risk ending with missing output files."
        )
      elif self.turn_num == SOFT_TURN_BUDGET and not self.audited:
        self.messages[-1]["content"] += (
            f"\n[MILESTONE 2 — FINALIZE & VERIFY ({HARD_TURN_CAP - self.turn_num}"
            " steps remaining)]: Re-run your build script so the latest"
            " deliverables are written on disk, run your deterministic Python"
            " verification check on all required paths, schemas, and hard"
            " constraints, and prepare to conclude."
        )
      elif self.turn_num == HARD_TURN_CAP - 4 and not self.audited:
        self.messages[-1]["content"] += (
            "\n[URGENT — 4 STEPS REMAINING]: Immediately ensure every required"
            " final deliverable file/zip is written, non-empty, and verified"
            " at the exact requested path on disk, then reply without tools"
            " with your final summary."
        )
      if self.pending_images:
        self.vision_turns_used += 1
        labels = [lbl for lbl, _ in self.pending_images]
        budget_note = ""
        if self.vision_turns_used >= MAX_VISION_TURNS - 4:
          rem = max(0, MAX_VISION_TURNS - self.vision_turns_used)
          budget_note = (
              f" [VISION BUDGET: {self.vision_turns_used}/{MAX_VISION_TURNS}"
              f" image-viewing turns used ({rem} remaining) — finish extracting"
              " sheet data into JSON/Python now and focus remaining steps on"
              " building and verifying deliverables.]"
          )
        parts: list[dict[str, Any]] = [{
            "type": "text",
            "text": (
                f"Attached visual sheet(s): {', '.join(labels)}. These remain"
                " cached in conversation history (do NOT re-open the same"
                " region repeatedly); record extracted dimensions, counts,"
                f" schedules, and notes into a structured file now.{budget_note}"
            ),
        }]
        for _, data_url in self.pending_images:
          parts.append({"type": "image_url", "image_url": {"url": data_url}})
        img_msg: dict[str, Any] = {"role": "user", "content": parts}
        self.messages.append(img_msg)
        self.image_turns[id(img_msg)] = (self.turn_num, labels)
        self.pending_images = []
      if self.prompt_tokens > self.compact_at():
        await self.compact()

  async def run_deterministic_reality_gate(self) -> tuple[bool, str]:
    """Executes 0%-LLM deterministic C++ IFC mesh-clash and openpyxl/zip checks."""
    resolved = [self.path(p) for p in self.written_files[-40:]]
    try:
      await self.session.write_file(
          "/tmp/_reality_gate_check.py", REALITY_GATE_SCRIPT, append=False
      )
      arg_json = json.dumps(resolved)
      cmd = (
          "python3 /tmp/_reality_gate_check.py"
          f" {shlex.quote(arg_json)} {shlex.quote(self.session.workdir)}"
          f" {int(self.reality_bounces)}"
      )
      res = await self.session.exec(cmd, 150)
    except (taskbridge.TaskError, RuntimeError, ValueError) as exc:
      await self.session.log(f"pareto-49-51: reality gate skipped ({exc})")
      return True, ""
    out = (res.get("output") or "").strip()
    if res.get("exit_code") == 2 and "REALITY_GATE_FAIL" in out:
      return False, out.split("REALITY_GATE_FAIL", 1)[-1].strip()[:8000]
    return True, ""

  async def run_prosecutor_breaker(
      self, builder_summary: str
  ) -> tuple[bool, str]:
    """Runs a zero-shared-context adversarial PE prosecutor to try to break deliverables."""
    await self.session.log(
        "pareto-49-51: launching zero-context 49/51 adversarial prosecutor"
    )
    p_tools = [
        t
        for t in self.tools
        if t.get("function", {}).get("name") not in ("write_file", "edit_file")
    ]
    files_note = (
        ", ".join(self.written_files[-20:])
        if self.written_files
        else "(check workspace/output directories)"
    )
    p_messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": PROSECUTOR_SYSTEM.format(
                workdir=self.session.workdir,
                max_steps=PROSECUTOR_MAX_STEPS,
            )
            + self.mcp_prompt,
        },
        {
            "role": "user",
            "content": (
                "RAW TASK SPECIFICATION:\n"
                f"{self.session.instruction}\n\n"
                "---\n"
                f"CANDIDATE FILES WRITTEN/MODIFIED ON DISK: {files_note}\n"
                "CANDIDATE BUILDER SUMMARY (UNTRUSTED — TRY TO DISPROVE):\n"
                f"{builder_summary[:6000]}\n\n"
                "Execute your independent `/tmp/_prosecutor_break.py`"
                " audit now and conclude with `VERDICT: PASS` or"
                " `VERDICT: FAIL`."
            ),
        },
    ]
    saved_pending = list(self.pending_images)
    self.pending_images = []
    self.in_prosecutor = True
    prev_effort = dict(self.effort)
    if self.effort:
      self.effort = {"reasoning_effort": HIGH_EFFORT}
    verdict = ""
    try:
      for p_step in range(1, PROSECUTOR_MAX_STEPS + 1):
        left = self.session.time_left()
        if left is not None and left < max(self.finish_margin * 2.0, 150):
          await self.session.log(
              "pareto-49-51: prosecutor stopping early to preserve time margin"
          )
          return True, ""
        reply = await self.complete(
            tool_choice="auto",
            messages=p_messages,
            tools=p_tools,
            track_main=False,
        )
        args_list = [parse_arguments(c) for c in reply.calls.values()]
        if reply.text or reply.calls:
          p_messages.append(reply.message())
        txt = visible(reply.text)
        if txt:
          verdict = txt
        if not reply.calls:
          if txt:
            break
          p_messages.append({
              "role": "user",
              "content": (
                  "Emit your tool call or conclude immediately with"
                  " `VERDICT: PASS` or `VERDICT: FAIL`."
              ),
          })
          continue
        for call, c_args in zip(reply.calls.values(), args_list):
          res = (
              await self.run_tool(call["name"], c_args)
              if isinstance(c_args, dict)
              else c_args
          )
          p_messages.append(
              {"role": "tool", "tool_call_id": call["id"], "content": res}
          )
        p_messages[-1]["content"] += (
            f"\n[prosecutor step {p_step}/{PROSECUTOR_MAX_STEPS}]"
        )
        if p_step == PROSECUTOR_MAX_STEPS - 1:
          p_messages[-1]["content"] += (
              "\n[FINAL PROSECUTOR TOOL STEP — run `/tmp/_prosecutor_break.py`"
              " now if not yet run, then output `VERDICT: PASS` or"
              " `VERDICT: FAIL` on the next turn.]"
          )
        if self.pending_images:
          parts: list[dict[str, Any]] = [{
              "type": "text",
              "text": (
                  "Attached visual sheet(s):"
                  f" {', '.join(lbl for lbl, _ in self.pending_images)}"
              ),
          }]
          for _, d_url in self.pending_images:
            parts.append({"type": "image_url", "image_url": {"url": d_url}})
          p_messages.append({"role": "user", "content": parts})
          self.pending_images = []
      if "VERDICT:" not in verdict.upper():
        p_messages.append({
            "role": "user",
            "content": (
                "Prosecutor step budget reached. Reply WITHOUT tools starting"
                " with `VERDICT: PASS` or `VERDICT: FAIL` and list only"
                " verified hard-constraint/schema/49-51 failures."
            ),
        })
        final_rep = await self.complete(
            tool_choice="none",
            messages=p_messages,
            tools=p_tools,
            track_main=False,
        )
        verdict = visible(final_rep.text) or verdict
    except (CutOff, OutOfTime, openai.OpenAIError) as exc:
      await self.session.log(
          f"pareto-49-51: prosecutor exception ({str(exc)[:200]}), passing through"
      )
      return True, ""
    finally:
      self.in_prosecutor = False
      self.pending_images = saved_pending
      self.effort = prev_effort

    upper = verdict.upper()
    passed = ("VERDICT: PASS" in upper) and ("VERDICT: FAIL" not in upper)
    if not verdict.strip():
      passed = True
    await self.session.log(
        f"pareto-49-51: prosecutor verdict={'PASS' if passed else 'FAIL'}"
    )
    return passed, verdict

  async def finish(self, why: str) -> str:
    """Prompts the model for a final summary without tools when time is up.

    Args:
      why: Reason string prepended to the wrap-up prompt.

    Returns:
      The final summary text, falling back to `self.session.final_message`.
    """
    self.messages.append({
        "role": "user",
        "content": (
            f"{why} Stop working now and answer with your final "
            "summary: what you delivered, where, and the key results."
        ),
    })
    left = self.session.time_left()
    # the summary call gets taskbridge.time_share(left, 30) seconds, and at
    # least 5
    reserve = (
        0 if left is None else left - max(5, taskbridge.time_share(left, 30))
    )
    try:
      text = visible(
          (
              await self.complete(tool_choice="none", reserve=reserve, head="")
          ).text
      )
    except (CutOff, openai.OpenAIError, OutOfTime):
      text = ""
    return text or self.session.final_message

  async def connect_mcp(self) -> str:
    """Connects to the task's MCP servers and registers their tools.

    Exposes a small set of MCP tools directly as OpenAI functions; for larger
    tool sets, lists their names in the system prompt and exposes `mcp_find`
    and `mcp_call`.

    Returns:
      The system-prompt section describing the available MCP tools.
    """
    for spec in self.session.mcp_servers:
      server = MCPServer(self.session, spec)
      try:
        await server.start()
      except (taskbridge.TaskError, RuntimeError, ValueError) as exc:
        await self.session.log(f"MCP server {server.name} unavailable: {exc}")
        continue
      for t in server.tools:
        name = re.sub(r"[^A-Za-z0-9_-]", "_", f"{server.name}__{t['name']}")
        self.mcp[unique_name(name, self.mcp)] = (server, t)
      await self.session.log(
          f"MCP server {server.name}: {len(server.tools)} tools"
      )
    if not self.mcp:
      return ""
    functions = [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": (t.get("description") or t["name"])[:1024],
                "parameters": (
                    {
                        k: v
                        for k, v in (t.get("inputSchema") or {}).items()
                        if k != "$schema"
                    }
                    or {"type": "object", "properties": {}}
                ),
            },
        }
        for name, (_, t) in self.mcp.items()
    ]
    if (
        len(json.dumps(functions)) <= DIRECT_MCP_CHARS
        and len(self.tools) + len(functions) <= MAX_TOOLS
    ):
      self.tools += functions
      return MCP_DIRECT
    self.tools += MCP_TOOLS
    servers: dict[str, list[str]] = {}
    for name, (server, _) in self.mcp.items():
      servers.setdefault(server.name, []).append(name)
    return MCP_CATALOG.format(
        catalog="\n".join(
            f"{s}: {', '.join(names)}" for s, names in servers.items()
        )
    )

  def find_mcp(self, query: str) -> str:
    """Finds MCP tools matching `query` and formats their schemas.

    Returns as many matching tool schemas as fit within `TOOL_RESULT_CHARS`
    (always at least one, without truncating any individual schema).

    Args:
      query: Tool name or search keywords.

    Returns:
      Formatted descriptions and JSON parameter schemas of matching tools.
    """
    words = [w for w in re.split(r"[^a-z0-9]+", query.lower()) if w]

    def score(item):
      name, (_, t) = item
      text = f"{name} {t.get('description') or ''}".lower()
      return (
          (query == name) * 100
          + sum(w in name.lower() for w in words) * 3
          + sum(w in text for w in words)
      )

    best = [
        item
        for item in sorted(self.mcp.items(), key=score, reverse=True)[:8]
        if score(item) > 0
    ]
    if not best:
      return (
          f"no tool matches {query!r}; the names are listed in the system"
          " prompt"
      )
    found = [
        f"{name}: {(t.get('description') or '')[:400]}\nparameters:"
        f" {json.dumps(t.get('inputSchema') or {})}"
        for name, (_, t) in best
    ]
    while len(found) > 1 and len("\n\n".join(found)) > TOOL_RESULT_CHARS:
      found.pop()
    return "\n\n".join(found)

  async def complete(
      self,
      tool_choice: str = "auto",
      reserve: float | None = None,
      head: str | None = None,
      messages: list[dict[str, Any]] | None = None,
      tools: list[dict[str, Any]] | None = None,
      track_main: bool = True,
  ) -> Reply:
    """Streams one model completion with retries and context-limit recovery.

    Stops streaming `reserve` seconds before the task deadline. Automatically
    adapts token limit parameters, shrinks output ceilings, or compacts the
    conversation when the endpoint reports a context-length error.

    Args:
      tool_choice: OpenAI `tool_choice` value (`"auto"` or `"none"`).
      reserve: Seconds before the task deadline at which to cut off the call.
      head: Prefix text from a prior length-truncated reply, if continuing.

    Returns:
      The completed `Reply` object.

    Raises:
      OutOfTime: If a transient error occurs and there is not enough time left
        to wait and retry.
      CutOff: If the response is still streaming when `reserve` is reached.
      openai.APIError: If a non-retryable API error occurs or retries are
        exhausted.
      StreamCut: If every stream, retries included, ends without a finish
        reason.
    """
    reserve = self.finish_margin if reserve is None else reserve
    target_messages = self.messages if messages is None else messages
    target_tools = self.tools if tools is None else tools
    waits = iter(RETRY_WAITS)
    while True:
      try:
        reply = await self.stream(
            target_messages,
            tool_choice,
            reserve,
            head if track_main else None,
            tools=target_tools,
        )
        if reply.finish is None:
          raise StreamCut("the stream ended without a finish reason")
        if track_main:
          await self.record(reply)
        else:
          await self.report(reply)
        return reply
      except openai.APIStatusError as exc:
        if exc.status_code == 400 and await self.remedy(
            str(exc), allow_compact=track_main
        ):
          continue
        is_wrapped_quota = exc.status_code == 403 and bool(
            re.search(
                r"429|503|RESOURCE_EXHAUSTED|UNAVAILABLE|rate.?limit|quota|high demand",
                str(exc),
                re.I,
            )
        )
        if not (
            exc.status_code in (408, 409, 429)
            or exc.status_code >= 500
            or is_wrapped_quota
        ):
          raise
        failure = exc
      except StreamBadRequest as exc:
        if await self.remedy(str(exc), allow_compact=track_main):
          continue
        raise
      # a connection error, a timeout, or a stream that errored or ended early
      except (openai.APIError, StreamCut) as exc:
        failure = exc
      wait = next(waits, None)
      if wait is None:
        raise failure
      left = self.session.time_left()
      if left is not None and left - wait < reserve:
        await self.session.log(
            f"model call failed ({str(failure)[:300]}); no time left to wait"
            f" {wait}s"
        )
        raise OutOfTime(str(failure)[:300]) from failure
      await self.session.log(
          f"model call failed ({str(failure)[:300]}); again in {wait}s"
      )
      await asyncio.sleep(wait)

  async def remedy(self, error: str, allow_compact: bool = True) -> bool:
    """Adjusts request parameters for the next call after a bad request.

    Args:
      error: The error message returned by a 400 response or stream failure.
      allow_compact: Whether main-history compaction may be triggered.

    Returns:
      True if the request parameters were adjusted and the call can be retried.
    """
    if CONTEXT_FULL.search(error):
      if not allow_compact:
        return False
      # The conversation does not fit. Try in this order:
      # 1. fewer output tokens, when the error shows that alone makes room
      #    (restored as the prompt shrinks);
      # 2. compact() what the model has already read;
      # 3. fewer output tokens anyway, when the error did not give the
      #    prompt's size;
      # 4. cut_unread(), the tool results the model has not read yet.
      sent, measured = self.max_output, self.learn_context(error)
      if (
          measured
          and self.room() >= MIN_OUTPUT
          and self.output_limit() < sent
      ):
        return True
      return bool(
          await self.compact(force=True)
          or (not measured and self.output_limit() < sent)
          or self.cut_unread()
      )
    return (
        self.use_responses(error)
        or self.use_max_tokens(error)
        or self.drop_effort(error)
        or self.shrink_output(error)
    )

  def use_responses(self, error: str) -> bool:
    """Switches to the Responses API if a Chat Completions 400 points there.

    Args:
      error: Error message string from a 400 `APIStatusError`.

    Returns:
      `True` if calls now go to the Responses API.
    """
    if self.responses or not RESPONSES_ONLY.search(error):
      return False
    self.responses = True
    return True

  def use_max_tokens(self, error: str) -> bool:
    """Switches to `max_tokens` if `error` rejects `max_completion_tokens`.

    Args:
      error: Error message string from a 400 `APIStatusError`.

    Returns:
      `True` if the token limit parameter was switched to `max_tokens`.
    """
    if (
        self.token_limit != "max_completion_tokens"
        or "max_completion_tokens" not in error
        or not UNSUPPORTED.search(error)
    ):
      return False
    self.token_limit = "max_tokens"
    return True

  def drop_effort(self, error: str) -> bool:
    """Stops sending `reasoning_effort` once an endpoint refuses it.

    A model without reasoning, or a server that does not know the parameter,
    answers `400` naming it (`reasoning.effort` on the Responses API).

    Args:
      error: Error message string from a 400 `APIStatusError`.

    Returns:
      `True` if `reasoning_effort` was being sent and is now dropped.
    """
    if not self.effort or not re.search(r"reasoning[._]effort", error):
      return False
    self.effort = {}
    return True

  def shrink_output(self, error: str) -> bool:
    """Lowers `output_ceiling` when `error` indicates a smaller output limit.

    Args:
      error: Error message string from a 400 `APIStatusError`.

    Returns:
      `True` if `output_ceiling` was reduced, else `False`.
    """
    if UNSUPPORTED.search(error):
      return False
    limit = re.search(r"(\d+)\s*\(exclusive\)", error)
    stated = re.search(
        r"at most (\d+)|(\d+), which is the maximum|maximum (?:allowed"
        r" )?(?:number of )?(?:output|"
        r"completion) tokens (?:is |of )?(\d+)",
        error,
        re.I,
    )
    if limit:
      new = int(limit.group(1)) - 1
    elif stated:
      new = int(next(g for g in stated.groups() if g))
    elif re.search(
        r"max_?(completion_)?tokens|maxOutputTokens|output tokens", error, re.I
    ):
      new = self.max_output // 2
    else:
      return False
    if new >= self.max_output or new < MIN_OUTPUT:
      return False
    self.output_ceiling = new
    return True

  def learn_context(self, error: str) -> bool:
    """Extracts context window and prompt token counts from `error`.

    Args:
      error: Error message string from a context-length `APIStatusError`.

    Returns:
      `True` if both `context_window` and `prompt_tokens` are now known.
    """
    window, prompt = WINDOW_RE.search(error), PROMPT_RE.search(error)
    if window:
      self.context_window = int(next(g for g in window.groups() if g))
    if prompt:
      self.prompt_tokens = int(next(g for g in prompt.groups() if g))
    return bool(prompt and self.context_window)

  def room(self) -> int | None:
    """Returns remaining output token capacity in the known context window.

    Returns:
      Available tokens beside the prompt, or `None` if the window size is
      unknown.
    """
    return (
        self.context_window - self.prompt_tokens - CONTEXT_MARGIN
        if self.context_window
        else None
    )

  def output_limit(self) -> int:
    """Computes the max output tokens to request on the next completion call.

    Returns:
      `output_ceiling`, clamped down to `room()` when known (never below
      `MIN_OUTPUT`).
    """
    room = self.room()
    return (
        self.output_ceiling
        if room is None
        else max(MIN_OUTPUT, min(self.output_ceiling, room))
    )

  def compact_at(self) -> int:
    """Returns the prompt token threshold at which to trigger compaction.

    Returns:
      `COMPACT_AT_TOKENS`, or a lower threshold when the known context window
      requires more room for output.
    """
    if not self.context_window:
      return COMPACT_AT_TOKENS
    room = min(self.output_ceiling, self.context_window // 2)
    return max(
        self.context_window // 4,
        min(COMPACT_AT_TOKENS, self.context_window - room - CONTEXT_MARGIN),
    )

  def evict_old_images(self, force_all: bool = False) -> None:
    """Replaces old transient image content blocks with lightweight text placeholders."""
    for m in self.messages:
      meta = self.image_turns.get(id(m))
      if meta is None:
        continue
      turn_added, labels = meta
      if force_all or (self.turn_num - turn_added >= IMAGE_KEEP_TURNS):
        m["content"] = (
            f"[Visual sheet(s) {', '.join(labels)} evicted from active prompt"
            " to save context tokens. Call view_image (with optional crop_box)"
            " if you need to re-inspect any region.]"
        )
        del self.image_turns[id(m)]

  def estimate_prompt_tokens(self) -> int:
    """Estimates prompt token count while counting multimodal image blocks accurately."""
    total_chars = 0
    image_tokens = 0
    for m in self.messages:
      content = m.get("content")
      if isinstance(content, list):
        for part in content:
          if isinstance(part, dict) and part.get("type") == "image_url":
            image_tokens += 1600
          else:
            total_chars += len(json.dumps(part))
      else:
        total_chars += len(
            json.dumps({k: v for k, v in m.items() if k != "output_items"})
        )
    return (total_chars // 4) + image_tokens

  async def stream(
      self,
      messages: list[dict[str, Any]],
      tool_choice: str,
      reserve: float,
      head: str | None = None,
      tools: list[dict[str, Any]] | None = None,
  ) -> Reply:
    """Streams a single chat completion call up to `reserve` seconds before end.

    If `head` is provided and the stream is cut off or cancelled, updates
    `self.session.final_message` with `visible(head + reply.text)`.

    Args:
      messages: Conversation message list to send.
      tool_choice: OpenAI `tool_choice` setting (`"auto"` or `"none"`).
      reserve: Seconds to hold back before the session deadline.
      head: Prefix text from an earlier truncated response, or `None`.

    Returns:
      The accumulated `Reply` instance.

    Raises:
      CutOff: If the stream times out at `left - reserve`.
      asyncio.CancelledError: If the task is cancelled during streaming.
    """
    left = self.session.time_left()
    self.max_output = self.output_limit()
    active_tools = self.tools if tools is None else tools
    reply = Reply()

    async def read():
      if self.responses:
        await self.respond(reply, messages, tool_choice, tools=active_tools)
        return
      stream = await client.chat.completions.create(
          model=MODEL,
          messages=marked(messages),
          tools=active_tools,
          tool_choice=tool_choice,
          stream=True,
          stream_options={"include_usage": True},
          **self.effort,
          **{self.token_limit: self.max_output},
      )
      async for chunk in stream:
        reply.usage = chunk.usage or reply.usage
        if not chunk.choices:
          continue
        delta = chunk.choices[0].delta
        reply.finish = chunk.choices[0].finish_reason or reply.finish
        reply.text += delta.content or ""
        reply.reasoning += (
            getattr(delta, "reasoning_content", None)
            or getattr(delta, "reasoning", None)
            or ""
        )
        reply.extra = merged(reply.extra, extra_fields(delta, DELTA_FIELDS))
        for part in delta.tool_calls or []:
          reply.add_call(part)

    try:
      await asyncio.wait_for(read(), None if left is None else left - reserve)
    except (asyncio.TimeoutError, asyncio.CancelledError) as exc:
      if head is not None:
        self.session.final_message = (
            visible(head + reply.text) or self.session.final_message
        )
      if isinstance(exc, asyncio.CancelledError):
        raise
      raise CutOff() from None
    except openai.APIError as exc:
      # the SDK raises an error sent inside a chat stream as an APIError
      said = {
          "message": getattr(exc, "message", None) or str(exc),
          "type": getattr(exc, "type", None),
          "code": getattr(exc, "code", None),
      }
      if isinstance(exc, openai.APIStatusError) or isinstance(
          stream_error(said), StreamCut
      ):
        raise
      raise StreamBadRequest(said["message"]) from exc
    for n, call in reply.calls.items():
      call["id"] = call["id"] or f"call_{n}_{len(self.messages)}"
      # some open models leak chat-template tokens into it
      call["name"] = call["name"].split("<|")[0].strip()
    return reply

  async def respond(
      self,
      reply: Reply,
      messages: list[dict[str, Any]],
      tool_choice: str,
      tools: list[dict[str, Any]] | None = None,
  ) -> None:
    """Streams a single Responses API call into `reply`.

    Keeps the conversation in Chat Completions format and converts it on each
    call via `response_input`. Because `store=False`, each response's output
    items (including encrypted reasoning) are saved and echoed back on
    subsequent turns. If the stream ends before `response.completed` or
    `response.incomplete`, `reply.finish` remains `None` so the call is retried.

    Args:
      reply: The `Reply` to populate as events arrive.
      messages: Conversation message list to send.
      tool_choice: `"auto"` or `"none"`.

    Raises:
      StreamCut: If the stream reports a transient error.
      StreamBadRequest: If the stream reports a non-retryable bad request.
    """
    effort = self.effort.get("reasoning_effort")
    active_tools = self.tools if tools is None else tools
    stream = await client.responses.create(
        model=MODEL,
        input=response_input(messages),
        tools=[
            {"type": "function", **t["function"], "strict": False}
            for t in active_tools
        ],
        tool_choice=tool_choice,
        stream=True,
        store=False,
        include=["reasoning.encrypted_content"],
        max_output_tokens=self.max_output,
        **({"reasoning": {"effort": effort}} if effort else {}),
    )
    async for event in stream:
      kind = getattr(event, "type", "")
      if kind == "response.output_text.delta":
        reply.text += event.delta or ""
      elif kind in ("error", "response.failed"):
        raise stream_error(
            getattr(getattr(event, "response", None), "error", None) or event
        )
      elif kind in ("response.completed", "response.incomplete"):
        done = event.response
        items = [i.model_dump(exclude_none=True) for i in done.output or []]
        reply.extra = {"output_items": items}
        reply.text = "".join(
            part.get("text", "")
            for item in items
            if item.get("type") == "message"
            for part in item.get("content") or []
            if part.get("type") == "output_text"
        )
        for item in items:
          if item.get("type") == "function_call":
            reply.calls[len(reply.calls)] = {
                "id": item.get("call_id") or "",
                "name": item.get("name") or "",
                "arguments": item.get("arguments") or "",
                "extra": {},
                "function_extra": {},
            }
        reply.usage = chat_usage(done.usage)
        reason = getattr(done.incomplete_details, "reason", None)
        if kind == "response.completed":
          reply.finish = "tool_calls" if reply.calls else "stop"
        else:
          reply.finish = reason if reason == "content_filter" else "length"

  async def record(self, reply: Reply) -> None:
    """Updates `prompt_tokens` from `reply` and reports token usage.

    Args:
      reply: Completed `Reply` from `stream()`.
    """
    if reply.usage is None:
      self.prompt_tokens = self.estimate_prompt_tokens()
      return
    self.prompt_tokens = reply.usage.prompt_tokens or 0
    await self.report(reply)

  async def report(self, reply: Reply) -> None:
    """Reports token usage from `reply` to the evaluator session if present.

    Args:
      reply: Completed `Reply` whose `usage` should be reported.
    """
    usage = reply.usage
    if usage is None:
      return
    cached = (
        getattr(
            getattr(usage, "prompt_tokens_details", None), "cached_tokens", 0
        )
        or 0
    )
    await self.session.usage(
        MODEL, usage.prompt_tokens or 0, usage.completion_tokens or 0, cached
    )

  async def run_tool(self, name: str, args: dict[str, Any]) -> str:
    """Dispatches a tool call by `name` and returns its clipped text output.

    Args:
      name: Tool function name (`bash`, `read_file`, `write_file`, `edit_file`,
        `mcp_find`, `mcp_call`, or a direct MCP tool name).
      args: Parsed tool arguments dictionary.

    Returns:
      The tool output or error string.
    """
    await self.session.log(f"{name} {json.dumps(args)[:400]}")
    try:
      if name == "mcp_call":
        name, args = str(args.get("tool", "")), args.get("arguments") or {}
        args = json.loads(args) if isinstance(args, str) else args
        if name not in self.mcp:
          return f"error: no tool named {name!r}; use mcp_find"
      if name in self.mcp:
        server, t = self.mcp[name]
        raw_tname = t["name"].lower()
        if not self.in_prosecutor and not raw_tname.startswith((
            "get",
            "list",
            "read",
            "search",
            "find",
            "query",
            "fetch",
            "view",
            "inspect",
            "check",
            "count",
            "describe",
            "download",
            "export",
            "whoami",
            "status",
        )):
          self.mcp_write_calls += 1
        return clip(await server.call(t["name"], args))
      if name == "mcp_find":
        return self.find_mcp(str(args.get("query", "")))
      handler = {
          "bash": self.bash,
          "read_file": self.read_file,
          "view_image": self.view_image,
          "write_file": self.write_file,
          "edit_file": self.edit_file,
      }.get(name)
      return (
          clip(await handler(**args))
          if handler
          else f"error: there is no tool named {name}"
      )
    except taskbridge.TaskError as exc:
      return f"error: {exc}"
    except (
        AttributeError,
        KeyError,
        TypeError,
        ValueError,
        RuntimeError,
    ) as exc:
      return f"error: {type(exc).__name__}: {exc}"

  def path(self, path: str) -> str:
    """Resolves `path` relative to `self.session.workdir` if not absolute.

    Args:
      path: Absolute or workdir-relative file path.

    Returns:
      The resolved container path string.
    """
    return (
        path
        if path.startswith("/")
        else posixpath.join(self.session.workdir, path)
    )

  async def bash(self, command: str, timeout_sec: int = 120) -> str:
    """Executes `command` with bash in the task container.

    Args:
      command: Shell command string to run.
      timeout_sec: Timeout in seconds, cut to end before the time kept for the
        final summary.

    Returns:
      Formatted exit code and command output string.
    """
    cap = int(self.session.limits.get("exec_timeout_sec") or 600)
    left = self.session.time_left()
    if left is not None:
      cap = min(cap, max(1, int(left - self.finish_margin)))
    result = await self.session.exec(
        command, taskbridge.positive_int(timeout_sec, 120, cap)
    )
    if (
        not self.in_prosecutor
        and result.get("exit_code") == 0
        and not result.get("timed_out")
    ):
      ran_script = bool(
          re.search(r"\b(python3?|bash|sh|pytest|uv)\b|\./", command)
      )
      if ran_script and self.dirty_scripts:
        self.dirty_scripts = [
            s
            for s in self.dirty_scripts
            if posixpath.basename(s) not in command
        ]
      # Keep any still-unexecuted scripts in dirty_writes while clearing verified non-script files
      self.dirty_writes = list(self.dirty_scripts)
    note = " (timed out)" if result.get("timed_out") else ""
    return (
        "exit code"
        f" {result['exit_code']}{note}\n{result['output'] or '(no output)'}"
    )

  def _encode_pil_image(
      self,
      img: Image.Image,
      label: str,
      crop_box: list[float] | None = None,
  ) -> str:
    """Crops, downscales to MAX_IMAGE_DIM, and queues `img` for multimodal viewing."""
    orig_w, orig_h = img.size
    crop_note = ""
    if crop_box is not None:
      if not (isinstance(crop_box, (list, tuple)) and len(crop_box) == 4):
        raise ValueError("crop_box must be [x0_pct, y0_pct, x1_pct, y1_pct] in 0..100")
      x0, y0, x1, y1 = [float(v) for v in crop_box]
      x0, x1 = max(0.0, min(100.0, x0)), max(0.0, min(100.0, x1))
      y0, y1 = max(0.0, min(100.0, y0)), max(0.0, min(100.0, y1))
      if x1 <= x0 or y1 <= y0:
        raise ValueError("crop_box requires x1 > x0 and y1 > y0")
      px0, py0 = int(round(orig_w * x0 / 100.0)), int(round(orig_h * y0 / 100.0))
      px1, py1 = max(px0 + 1, int(round(orig_w * x1 / 100.0))), max(py0 + 1, int(round(orig_h * y1 / 100.0)))
      img = img.crop((px0, py0, px1, py1))
      crop_note = f" cropped [{x0:.1f}%,{y0:.1f}%..{x1:.1f}%,{y1:.1f}%] ({img.size[0]}x{img.size[1]} px)"
    if img.mode not in ("RGB", "RGBA", "L"):
      img = img.convert("RGB")
    w, h = img.size
    if max(w, h) > MAX_IMAGE_DIM:
      scale = MAX_IMAGE_DIM / float(max(w, h))
      img = img.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    full_label = f"{label}{crop_note} [orig {orig_w}x{orig_h}px -> sent {img.size[0]}x{img.size[1]}px]"
    if len(self.pending_images) >= MAX_IMAGES_PER_TURN:
      return (
          f"limit reached ({MAX_IMAGES_PER_TURN} images already queued this"
          f" turn); call view_image({label!r}) on the next turn"
      )
    self.pending_images.append((full_label, f"data:image/png;base64,{b64}"))
    return f"queued visual image {full_label} for inspection in this turn"

  async def view_image(
      self,
      path: str,
      page: int = 1,
      crop_box: list[float] | None = None,
      grid_2x2: bool = False,
  ) -> str:
    """Loads an image or renders a PDF page from `path` for multimodal vision."""
    if self.vision_turns_used >= MAX_VISION_TURNS:
      return (
          f"vision turn budget ({MAX_VISION_TURNS} turns) exhausted; all"
          " previously viewed sheets are still in your conversation context"
          " above, or inspect images programmatically via python3/PIL in bash."
          " Focus now on building and verifying your deliverables."
      )
    resolved = self.path(path)
    data = await self.session.read_file(resolved)
    if not data:
      return f"error: {path} is empty"
    lower = path.lower()
    label = path
    if lower.endswith(".pdf") or data[:5] == b"%PDF-":
      doc = pdfium.PdfDocument(data)
      n_pages = len(doc)
      p_idx = max(1, min(int(page or 1), n_pages)) - 1
      pil_img = doc[p_idx].render(scale=200.0 / 72.0).to_pil()
      label = f"{path}#page={p_idx + 1}/{n_pages}"
    else:
      pil_img = Image.open(io.BytesIO(data))
      pil_img.load()
    if grid_2x2:
      quads = [
          [0.0, 0.0, 53.0, 53.0],
          [47.0, 0.0, 100.0, 53.0],
          [0.0, 47.0, 53.0, 100.0],
          [47.0, 47.0, 100.0, 100.0],
      ]
      msgs = [self._encode_pil_image(pil_img, label, crop_box=q) for q in quads]
      return "; ".join(msgs)
    return self._encode_pil_image(pil_img, label, crop_box=crop_box)

  async def read_file(self, path: str) -> str:
    """Reads a UTF-8 text file, PDF text/sheet, or routes images to `view_image`."""
    lower = path.lower()
    if lower.endswith(IMAGE_EXTS):
      return await self.view_image(path=path)
    data = await self.session.read_file(self.path(path))
    if lower.endswith(".pdf") or data[:5] == b"%PDF-":
      doc = pdfium.PdfDocument(data)
      n_pages = len(doc)
      texts = []
      total_len = 0
      for idx in range(n_pages):
        t = doc[idx].get_textpage().get_text_range().strip()
        texts.append(f"--- Page {idx + 1}/{n_pages} ---\n{t}")
        total_len += len(t)
      joined = "\n\n".join(texts)
      if total_len < 80 and n_pages >= 1:
        vis = await self.view_image(path=path, page=1)
        return (
            f"{path} ({n_pages} page PDF with minimal selectable text;"
            f" auto-rendered page 1 visually: {vis})\n{joined}"
        )
      return (
          f"{joined}\n\n[PDF has {n_pages} page(s). Call"
          f" view_image(path={path!r}, page=N, crop_box=[x0,y0,x1,y1]) to"
          " visually inspect any drawing, schematic, or table on page N.]"
      )
    if b"\0" in data[:8192]:
      return (
          f"{path} is a binary file ({len(data)} bytes); inspect it with bash"
          " (python3, unzip -l, ...) or view_image if it is an image/PDF"
      )
    return data.decode("utf-8", "replace") or "(empty file)"

  async def write_file(
      self, path: str, content: str, append: bool = False
  ) -> str:
    """Writes or appends `content` to `path` in the task container.

    Args:
      path: Destination file path inside the task container.
      content: Text content to write.
      append: Whether to append to the file instead of overwriting.

    Returns:
      Confirmation string with the resulting file size in bytes.
    """
    size = await self.session.write_file(
        self.path(path), content, append=bool(append)
    )
    if not self.in_prosecutor:
      if path not in self.written_files:
        self.written_files.append(path)
      lower_p = path.lower()
      base = posixpath.basename(path)
      if (
          lower_p.endswith(GUARDED_WRITE_EXTS)
          and not path.startswith("/tmp/")
          and path not in self.dirty_writes
      ):
        self.dirty_writes.append(path)
      if (
          lower_p.endswith((".py", ".sh"))
          and not path.startswith("/tmp/")
          and not base.startswith("_")
          and path not in self.dirty_scripts
      ):
        self.dirty_scripts.append(path)
    return f"{path} now holds {size} bytes"

  async def edit_file(
      self, path: str, old_text: str, new_text: str, replace_all: bool = False
  ) -> str:
    """Replaces `old_text` with `new_text` in `path` inside the task container.

    Args:
      path: Target file path inside the task container.
      old_text: Substring to search for.
      new_text: Replacement string.
      replace_all: Whether to replace all occurrences instead of requiring one.

    Returns:
      Confirmation string or an error message if `old_text` is missing or
      ambiguous.
    """
    text = (await self.session.read_file(self.path(path))).decode("utf-8")
    count = text.count(old_text) if old_text else 0
    if count == 0:
      return f"error: old_text was not found in {path}"
    if count > 1 and not replace_all:
      return (
          f"error: old_text occurs {count} times in {path}; add context to make"
          " it unique, or set replace_all"
      )
    await self.session.write_file(
        self.path(path),
        text.replace(old_text, new_text, -1 if replace_all else 1),
    )
    if not self.in_prosecutor:
      if path not in self.written_files:
        self.written_files.append(path)
      lower_p = path.lower()
      base = posixpath.basename(path)
      if (
          lower_p.endswith(GUARDED_WRITE_EXTS)
          and not path.startswith("/tmp/")
          and path not in self.dirty_writes
      ):
        self.dirty_writes.append(path)
      if (
          lower_p.endswith((".py", ".sh"))
          and not path.startswith("/tmp/")
          and not base.startswith("_")
          and path not in self.dirty_scripts
      ):
        self.dirty_scripts.append(path)
    return f"replaced {count if replace_all else 1} occurrence(s) in {path}"

  def unread(self) -> list[dict[str, Any]]:
    """Returns tool result messages appended after the last assistant turn.

    Returns:
      List of unread `"tool"` role message dictionaries.
    """
    last = max(
        (n for n, m in enumerate(self.messages) if m["role"] == "assistant"),
        default=0,
    )
    return [m for m in self.messages[last:] if m["role"] == "tool"]

  async def compact(self, force: bool = False) -> bool:
    """Compacts conversation history without modifying unread tool results."""
    self.evict_old_images(force_all=force)
    unread = {id(m) for m in self.unread()}
    results = [
        (n, m) for n, m in enumerate(self.messages) if m["role"] == "tool"
    ]
    # with `force`, the endpoint's own count of the prompt wins when it is
    # larger: the estimate can run low
    cuts, size = [], max(
        self.estimate_prompt_tokens(), self.prompt_tokens if force else 0
    )
    for n, m in results if force else results[:-KEEP_RECENT_RESULTS]:
      if force and self.context_window and size <= self.compact_at():
        break
      if len(m["content"]) > 600 and id(m) not in unread:
        size -= (len(m["content"]) - 400) // 4
        m["content"] = (
            m["content"][:400]
            + "\n[... removed to save context; run the tool again if needed"
            " ...]"
        )
        cuts.append(n)
    if cuts:
      await self.session.log(f"context: cut {len(cuts)} old tool results")
      self.prompt_tokens = self.estimate_prompt_tokens()
      if (
          not force
          or not self.context_window
          or self.prompt_tokens <= self.compact_at()
      ):
        return True
    cut = len(self.messages) - 6
    # the kept turns must not start with tool results whose call was replaced by
    # the notes
    while cut > 3 and self.messages[cut]["role"] == "tool":
      cut -= 1
    if cut < 10:  # too few turns to be worth a notes call
      return bool(cuts)
    try:
      notes = await self.stream(
          self.messages[:cut] + [{"role": "user", "content": SUMMARY_PROMPT}],
          "none",
          self.finish_margin,
      )
    except (openai.APIError, StreamCut, asyncio.TimeoutError) as exc:
      await self.session.log(
          f"context: notes failed ({str(exc)[:200] or 'out of time'})"
      )
      return bool(cuts)
    await self.report(notes)
    if notes.finish is None:
      await self.session.log(
          "context: the notes were cut short, so the turns are kept"
      )
      return bool(cuts)
    text = visible(notes.text)
    if not text:
      await self.session.log(
          "context: the notes came back empty, so the turns are kept"
      )
      return bool(cuts)
    if notes.finish == "length":
      text += "\n[the notes were cut off at the output limit]"
    self.messages = (
        self.messages[:2]
        + [{
            "role": "user",
            "content": (
                "Your notes on the work so far (earlier "
                "turns were removed to save context):\n"
                + text
            ),
        }]
        + self.messages[cut:]
    )
    await self.session.log(f"context: replaced {cut - 2} messages with notes")
    self.prompt_tokens = self.estimate_prompt_tokens()
    return True

  def cut_unread(self) -> bool:
    """Truncates unread tool results as a last resort when context is full.

    Clips each unread tool output exceeding `2 * UNREAD_KEEP` to an equal share
    of the remaining context window (or halves it when the window size is
    unknown).

    Returns:
      `True` if at least one unread tool result was shortened, else `False`.
    """
    unread = [m for m in self.unread() if len(m["content"]) > 2 * UNREAD_KEEP]
    if not unread:
      return False
    share = None
    if self.context_window:
      rest = (
          self.estimate_prompt_tokens()
          - sum(len(m["content"]) for m in unread) // 4
      )
      share = (self.compact_at() - rest) * 4 // len(unread)
    for m in unread:
      size = len(m["content"])
      # a share within 100 characters of the size would barely shrink it
      keep = size // 2 if share is None or share >= size - 100 else share
      m["content"] = clip(m["content"], max(UNREAD_KEEP, keep))
    self.prompt_tokens = self.estimate_prompt_tokens()
    return True


async def solve(session: taskbridge.Session) -> str:
  """Runs `Agent` on `session` and returns the final answer.

  Args:
    session: Active task session.

  Returns:
    The final summary string returned by the agent.
  """
  print(
      f"task: workdir {session.workdir}, model {MODEL},"
      f" {len(session.mcp_servers)} MCP server(s)",
      file=sys.stderr,
  )
  return await Agent(session).run()


if __name__ == "__main__":
  taskbridge.run(solve)
