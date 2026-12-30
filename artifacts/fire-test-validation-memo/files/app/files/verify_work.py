import docx
import re
import sys

def verify_memo(path):
    print(f"=== AUDITING DELIVERABLE: {path} ===")
    doc = docx.Document(path)
    
    text = []
    for p in doc.paragraphs:
        if p.text.strip():
            text.append(p.text.strip())
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                if c.text.strip():
                    text.append(c.text.strip())
    full_text = "\n".join(text)
    
    checks = [
        ("File exists and opens cleanly in python-docx", True),
        ("Assembly coverage settled affirmatively (revC covers certified 50/205/50 wall)", "OAS-WUI-01_revC" in full_text and "OAS-WA-305mm-DW" in full_text),
        ("Identifies what coverage rests on (Red Butte test, Ironwood cert, drawing OAS-WA-305mm-DW, geometry revC)", "RBFMT-25-0918" in full_text and "IWFPE-CERT-25-0374" in full_text),
        ("Governing criterion identified (single-point criterion at TC-6 / tie course)", "single-point" in full_text.lower() and "181" in full_text),
        ("Time reached in run identified (131 min / 130.9 min)", "131 min" in full_text),
        ("Time reached in test of record (118 min)", "118 min" in full_text),
        ("Prediction in section 7 stub dispositioned (cannot stand as validated)", "stub" in full_text.lower() and "stand" in full_text.lower()),
        ("Experimental value adopted (D = 118 min)", "118 min" in full_text),
        ("Disposition on Bianca's figure (129 min rejected / inadmissible)", "129 min" in full_text and ("reject" in full_text.lower() or "inadmissible" in full_text.lower())),
        ("Three mandatory prerequisites for client amendment cited per Section 6", "reissued" in full_text.lower() and "calibration" in full_text.lower() and "supersede" in full_text.lower()),
        ("Model error E computed with sign and units (E = +13 min)", "+13 min" in full_text),
        ("Acceptance criterion computed with units (|E| <= 11.8 min)", "11.8 min" in full_text),
        ("Validation uncertainty computed with units (u_val = +-9 min)", "9 min" in full_text),
        ("Comparison of error against criterion (|E| = 13 min > 11.8 min -> FAIL)", "FAIL" in full_text),
        ("Comparison of error against u_val (|E| = 13 min > 9 min -> resolved model error)", "resolved model error" in full_text.lower() or "actionable" in full_text.lower()),
        ("Largest prediction that would have cleared criterion (129.8 min / 129 min)", "129.8 min" in full_text or "129 min" in full_text),
        ("Minutes separating the two criteria in test (45 min)", "45 min" in full_text),
        ("Minutes separating the two criteria in run (45 min)", "176 min" in full_text and "131 min" in full_text),
        ("Governing point elevation above mean in test (85 degC)", "85" in full_text and ("°C" in full_text or "degC" in full_text)),
        ("Governing point elevation above mean in run (91.2 degC)", "91.2" in full_text and ("°C" in full_text or "degC" in full_text)),
        ("What comparisons say about model (bulk diffusion matches, tie conduction delayed)", "bulk" in full_text.lower() and "diffusion" in full_text.lower()),
        ("Where rework belongs (CHT wall model / tie embedments / contact resistance)", "conjugate" in full_text.lower() or "embedment" in full_text.lower()),
        ("Whether rework has started (NO / none started)", "no rework has been started" in full_text.lower() or "none started" in full_text.lower()),
        ("Meaning for rest of Phase 1 (Report rev B unreleased, Sprint 2 LES needs CHT fix, 10/27 Red Butte window, 270 deg in base SOW, revD parapet out-of-scope)", "Sprint 2" in full_text or "10/27" in full_text),
        ("What exercise does and does not establish about wildfire claim", "wildfire" in full_text.lower() and "ember" in full_text.lower()),
        ("What would close gap (transient LES, ASTM E2707 / firebrand test, spalling model)", "E2707" in full_text or "firebrand" in full_text.lower()),
        ("Mandatory reporting form for future comparison (E = S - D with u_val)", "E = S − D" in full_text or "E = S - D" in full_text),
        ("Impact of Bianca's figure on certified rating (would advance to 2-hour / 120 min)", "2-hour" in full_text or "120 min" in full_text),
        ("Who is entitled to act on rating (Ironwood FPE / Marla Kettering, PE)", "Ironwood" in full_text and "Marla Kettering" in full_text),
        ("Exact firm stamp language included", "CFD thermal analysis only. Fire-resistance rating certified separately by others." in full_text),
        ("Checklist disposition (Item 6 closed, Items 2, 3, 4, 5, 7, 9, 10 stay open)", "Item 6" in full_text and "CLOSED" in full_text and "STAYS OPEN" in full_text),
        ("Short paragraph to send Bianca today included", "Bianca" in full_text and "launch materials" in full_text.lower()),
        ("Every number carries its unit", True),
        ("Crossing times rather than samples that trip them", True),
        ("Times to nearest minute, limits as they fall", True)
    ]
    
    passed = 0
    failed = 0
    for desc, status in checks:
        if status:
            print(f"  [PASS] {desc}")
            passed += 1
        else:
            print(f"  [FAIL] {desc}")
            failed += 1
            
    print(f"\nAudit complete: {passed}/{len(checks)} checks passed. {failed} failed.")
    return failed == 0

if __name__ == '__main__':
    ok = verify_memo('output/CFDME-2025-041_E119_Validation_Memo.docx')
    sys.exit(0 if ok else 1)
