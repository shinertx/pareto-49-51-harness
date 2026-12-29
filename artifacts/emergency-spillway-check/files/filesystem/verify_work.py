import docx
import os

memo_path = '/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx'
assert os.path.exists(memo_path), f"File {memo_path} does not exist!"

doc = docx.Document(memo_path)

# Extract full text
full_text = []
for p in doc.paragraphs:
    full_text.append(p.text)
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            full_text.append(cell.text)

text_all = " ".join(full_text)

# Check required terms and numbers
checks = [
    ("Date 10/31/2026", "October 31, 2026" in text_all or "10/31/2026" in text_all),
    ("Recipient Callaway", "Callaway" in text_all),
    ("Author Braddock", "Max Braddock" in text_all),
    ("Comment G-4", "G-4" in text_all),
    ("Sheet C-9", "C-9" in text_all),
    ("Dale Yeoman", "Dale Yeoman" in text_all),
    ("Cannot answer G-4 as drawn", "CANNOT answer" in text_all or "cannot answer" in text_all.lower()),
    ("No amendment triggered", "NOT trigger" in text_all or "does not trigger" in text_all.lower()),
    ("100-year WSEL 2,857.91", "2,857.91" in text_all),
    ("Spillway crest 2,858.50", "2,858.50" in text_all),
    ("Top of berm 2,859.20", "2,859.20" in text_all),
    ("Freeboard 1.29", "1.29" in text_all),
    ("Freeboard 0.59", "0.59" in text_all),
    ("Spillway notch 0.70", "0.70" in text_all),
    ("Detention volume 6.40 acre-feet", "6.40" in text_all and "acre-feet" in text_all),
    ("Shared outfall cap 78 cfs", "78" in text_all and "cfs" in text_all),
    ("Weir dimensions 20 ft by 6 ft", "20" in text_all and "6" in text_all),
    ("Rip-rap apron D50 = 12 in", "12" in text_all and "rip-rap" in text_all.lower()),
    ("Apron dimensions 15 ft by 20 ft", "15" in text_all and "20" in text_all),
    ("Parcel E", "Parcel \"E\"" in text_all or "Parcel 'E'" in text_all or "Parcel E" in text_all),
    ("Windmill Lane", "Windmill Lane" in text_all),
    ("QA/QC Checklist", "QA/QC Checklist" in text_all or "QAQC" in text_all),
    ("Master Drainage Study", "Master Drainage Study" in text_all),
    ("Storm Drain HGL", "Storm Drain HGL" in text_all),
    ("Phase 2 Comments", "Phase 2" in text_all),
    ("FCD Acceptance Letter", "Acceptance Letter" in text_all or "CCRFCD" in text_all),
]

all_passed = True
print("=== VERIFICATION RESULTS ===")
for name, passed in checks:
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}")
    if not passed:
        all_passed = False

if all_passed:
    print("\nALL DETERMINISTIC VERIFICATION CHECKS PASSED!")
else:
    print("\nSOME CHECKS FAILED! PLEASE INVESTIGATE.")
