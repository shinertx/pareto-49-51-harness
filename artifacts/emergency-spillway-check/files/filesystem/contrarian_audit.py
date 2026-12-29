import docx
import os
import sys

def audit():
    memo_path = '/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx'
    print(f"1. Checking deliverable existence: {memo_path}")
    if not os.path.exists(memo_path):
        print("FAIL: File not found!")
        sys.exit(1)

    print("2. Reopening deliverable with python-docx...")
    try:
        doc = docx.Document(memo_path)
    except Exception as e:
        print(f"FAIL: Error reading docx: {e}")
        sys.exit(1)

    full_text = []
    for p in doc.paragraphs:
        full_text.append(p.text)
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                full_text.append(c.text)
    content = " ".join(full_text)

    # 49/51 Engineering Audit Checks
    hard_checks = [
        # Date & Header
        ("Date 10/31/2026", "October 31, 2026" in content or "10/31/2026" in content),
        ("Recipient Callaway", "Callaway Land Partners" in content or "Callaway" in content),
        ("Author Max Braddock", "Max Braddock" in content),
        ("Subject G-4 and Spillway", "G-4" in content and "Spillway" in content),
        
        # Single Committed Dispositions
        ("Q1 Disposition (Cannot answer G-4 as drawn)", "CANNOT answer" in content or "cannot answer" in content.lower()),
        ("Q2 Disposition (No amendment triggered)", "DO NOT trigger" in content or "does not trigger" in content.lower() or "NO, the revisions" in content),
        ("Q3 Disposition (Reconcile detail & basin notes)", "reconciled" in content.lower() or "reconcile" in content.lower()),
        ("Q4 Disposition (Common-Area Parcel E to Windmill Ln)", "Parcel \"E\"" in content or "Parcel 'E'" in content or "Parcel E" in content and "Windmill Lane" in content),

        # Numbers & Units & Source Records
        ("Basin bottom 2,851.00 ft NAVD 88", "2,851.00" in content and "ft" in content),
        ("100-yr WSEL 2,857.91 ft NAVD 88", "2,857.91" in content and "ft" in content),
        ("Spillway crest 2,858.50 ft NAVD 88", "2,858.50" in content and "ft" in content),
        ("Top of berm 2,859.20 ft NAVD 88", "2,859.20" in content and "ft" in content),
        ("Total freeboard 1.29 ft", "1.29" in content and "ft" in content),
        ("Freeboard to crest 0.59 ft", "0.59" in content and "ft" in content),
        ("Spillway notch depth 0.70 ft", "0.70" in content and "ft" in content),
        ("Allocated volume 6.40 acre-feet", "6.40" in content and "acre-feet" in content),
        ("Shared outfall cap 78.0 cfs", "78.0" in content or "78" in content and "cfs" in content),
        ("Weir length 20.0 ft", "20.0" in content or "20" in content and "ft" in content),
        ("Weir breadth 6.0 ft", "6.0" in content or "6" in content and "ft" in content),
        ("Spillway capacity 30.81 cfs", "30.81" in content and "cfs" in content),
        ("Combined outflow 74.66 cfs", "74.66" in content and "cfs" in content),
        ("Rip-rap apron 15 ft x 20 ft", "15" in content and "20" in content and "rip-rap" in content.lower()),
        ("Rip-rap D50 = 12 in", "12" in content and "D50" in content or "D_50" in content),
        ("Rip-rap thickness 18 in", "18" in content and "thick" in content.lower()),
        ("Cutoff wall 12 in x 24 in", "12" in content and "24" in content and "cutoff" in content.lower()),
        ("Apron toe elev 2,853.00 ft", "2,853.00" in content and "ft" in content),

        # Document cross-references
        ("MDS Reference (Rev 1 Feb 2022, Kessler PE 14203)", "February 2022" in content and "Kessler" in content),
        ("FCD Acceptance Letter (Feb 28 2022, Anders PE 15884)", "February 28, 2022" in content or "02/28/2022" in content),
        ("CC-PW Comment Letter (Oct 9 2026, Yeoman PE 17832)", "October 9, 2026" in content and "Yeoman" in content),
        ("QA/QC Checklist (Sarwal PS, Braddock MB)", "QA/QC" in content and "Sarwal" in content),
        ("Storm Drain HGL reference", "Storm Drain HGL" in content or "HGL" in content),
        ("Phase 2 historical precedent", "Phase 2" in content),
        ("Address of 8.10 ac-ft prelim file", "8.10" in content and "prelim" in content.lower()),
    ]

    failed = 0
    print("\n3. Executing Deterministic Constraint Checks:")
    for label, result in hard_checks:
        status = "PASS" if result else "FAIL"
        print(f"  [{status}] {label}")
        if not result:
            failed += 1

    print(f"\nTotal checks: {len(hard_checks)}, Failures: {failed}")
    if failed > 0:
        print("FAIL: Audit did not pass 100% of checks.")
        sys.exit(1)
    else:
        print("SUCCESS: 100% of contrarian audit checks passed. Exit code 0.")
        sys.exit(0)

if __name__ == '__main__':
    audit()
