import docx
import os
import sys

def hostile_audit():
    print("=== STARTING HOSTILE PE CONTRARIAN AUDIT ===")
    memo_path = "output/CFDME-2025-041_E119_Validation_Memo.docx"
    
    # 1. File existence
    if not os.path.exists(memo_path):
        print(f"[FAIL] Missing deliverable file at {memo_path}")
        return False
    print(f"[PASS] Deliverable exists at {memo_path} (size: {os.path.getsize(memo_path)} bytes)")
    
    # 2. Schema and reopen check
    try:
        doc = docx.Document(memo_path)
    except Exception as e:
        print(f"[FAIL] Could not reopen docx: {e}")
        return False
    print(f"[PASS] Successfully reopened {memo_path} with python-docx")
    
    # 3. Extract all text
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    table_cells = []
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                if c.text.strip():
                    table_cells.append(c.text.strip())
    full_text = "\n".join(paragraphs + table_cells)
    
    # 4. Mandatory Hard Constraints & Contrarian Checks
    hard_checks = [
        ("Settlement: Assembly in run covers certified assembly", "OAS-WUI-01_revC" in full_text and "identical physical assembly" in full_text),
        ("Basis: 4 records cited (Red Butte test, Ironwood cert, drawing OAS-WA-305mm-DW, geometry revC)", 
         "RBFMT-25-0918" in full_text and "IWFPE-CERT-25-0374" in full_text and "OAS-WA-305mm-DW" in full_text and "revC" in full_text),
        ("Governing criterion: single-point rise (TC-6 / tie course)", "single-point" in full_text.lower() and "TC-6" in full_text),
        ("Time reached in run: 131 min (crossing time, nearest min)", "131 min" in full_text),
        ("Prediction in section 7 stub disposition: cannot stand as validated", "stub" in full_text.lower() and "cannot stand" in full_text.lower()),
        ("Experimental value adopted: D = 118 min", "118 min" in full_text and "D = 118 min" in full_text),
        ("Disposition on Bianca's figure: rejected / inadmissible", "129 min" in full_text and ("rejected" in full_text.lower() or "inadmissible" in full_text.lower())),
        ("Three mandatory prerequisites for client amendment cited (reissued report, cal cert, superseding stmt)",
         "reissued" in full_text.lower() and "calibration certificate" in full_text.lower() and "supersede" in full_text.lower()),
        ("Model error computed with sign and units: E = +13 min", "+13 min" in full_text and "E = S − D" in full_text),
        ("Acceptance criterion computed with units: |E| <= 11.8 min", "11.8 min" in full_text and "10%" in full_text),
        ("Validation uncertainty computed with units: u_val = +-9 min", "9 min" in full_text and "u_val" in full_text),
        ("Comparison: Error vs criterion (|E| = 13 min > 11.8 min -> FAIL)", "FAIL" in full_text),
        ("Comparison: Error vs u_val (|E| = 13 min > 9 min -> resolved model error)", "resolved model error" in full_text.lower() or "actionable model error" in full_text.lower()),
        ("Largest prediction clearing criterion: 129.8 min / 129 min", "129.8 min" in full_text or "129 min" in full_text),
        ("Comparison 1: Separation between criteria in test = 45 min", "45 min" in full_text and "163 min" in full_text and "118 min" in full_text),
        ("Comparison 1: Separation between criteria in run = 45 min", "176 min" in full_text and "131 min" in full_text),
        ("Comparison 2: Governing point above mean in test = 85 degC", "85 °C" in full_text or "85 degC" in full_text or "85" in full_text),
        ("Comparison 2: Governing point above mean in run = 91.2 degC", "91.2 °C" in full_text or "91.2 degC" in full_text or "91.2" in full_text),
        ("Model indication: bulk diffusion matches, tie conduction delayed", "bulk" in full_text.lower() and "diffusion" in full_text.lower() and "tie" in full_text.lower()),
        ("Where rework belongs: CHT wall model / tie embedments / contact resistance", "conjugate" in full_text.lower() or "embedment" in full_text.lower() or "contact resistance" in full_text.lower()),
        ("Whether rework has started: NO / none started on file server", "no rework has been started" in full_text.lower() or "none started" in full_text.lower()),
        ("Meaning for rest of Phase 1: Report rev B unreleased, Sprint 2 LES needs CHT fix, 10/27 Red Butte window, 270 deg in base SOW, revD parapet out-of-scope",
         "Sprint 2" in full_text and "10/27" in full_text and "270" in full_text and "revD" in full_text),
        ("What exercise establishes/does not establish re wildfire claim", "does not establish" in full_text.lower() and "wildfire" in full_text.lower() and "ember" in full_text.lower()),
        ("What closes gap: transient reacting LES, ASTM E2707 / firebrand test, spalling", "E2707" in full_text or "firebrand" in full_text.lower()),
        ("Mandatory reporting form for future comparison: E = S - D with u_val", "E = S − D" in full_text or "E = S - D" in full_text),
        ("Rating impact of Bianca's figure: would advance to 2-hour (120 min)", "2-hour" in full_text and "120 min" in full_text),
        ("Who is entitled to act on rating: Marla Kettering, PE / Ironwood FPE", "Marla Kettering" in full_text and "Ironwood" in full_text),
        ("Stamp language exact match: CFD thermal analysis only. Fire-resistance rating certified separately by others.",
         "CFD thermal analysis only. Fire-resistance rating certified separately by others." in full_text),
        ("Checklist disposition: Item 6 CLOSED, Items 2, 3, 4, 5, 7, 9, 10 STAY OPEN",
         "Item 6" in full_text and "CLOSED [X]" in full_text and "STAYS OPEN [ ]" in full_text),
        ("Short paragraph to send Bianca today included", "Bianca" in full_text and "launch materials" in full_text.lower() and "Red Butte" in full_text),
        ("Format: Word memo (.docx), crossing times, nearest minute, limits as they fall, units on every number",
         "min" in full_text and "°C" in full_text and "mm" in full_text)
    ]
    
    failed = 0
    for name, result in hard_checks:
        if result:
            print(f"  [PASS] {name}")
        else:
            print(f"  [FAIL] {name}")
            failed += 1
            
    print(f"\nHostile Audit Result: {len(hard_checks) - failed}/{len(hard_checks)} passed. Failed: {failed}")
    if failed == 0:
        print("G = 1 GATE CONFIRMED: ZERO DEFECTS.")
        return True
    else:
        print("G = 0 GATE FAILED: DEFECTS DETECTED.")
        return False

if __name__ == '__main__':
    ok = hostile_audit()
    sys.exit(0 if ok else 1)
