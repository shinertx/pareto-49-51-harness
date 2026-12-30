import os
import sys
import openpyxl
import docx
import pypdf

print("="*60)
print("RUNNING DETERMINISTIC VERIFICATION AUDIT")
print("="*60)

# Check deliverables existence
output_files = [
    "output/DSR_Ph3_Resubmittal_Review_Memo.docx",
    "output/DSR_Ph3_Resubmittal_Review_Memo.pdf",
    "output/DSR_Ph3_Resubmittal_Review_Memo.md"
]

for f in output_files:
    if os.path.exists(f):
        size = os.path.getsize(f)
        print(f"[PASS] Deliverable found: {f} ({size:,} bytes)")
    else:
        print(f"[FAIL] Deliverable missing: {f}")
        sys.exit(1)

# Verify PDF properties
reader = pypdf.PdfReader("output/DSR_Ph3_Resubmittal_Review_Memo.pdf")
num_pages = len(reader.pages)
print(f"[INFO] PDF Page Count: {num_pages}")
if num_pages < 5:
    print("[FAIL] PDF too short for exhaustive memo!")
    sys.exit(1)

full_text = ""
for idx, page in enumerate(reader.pages):
    t = page.extract_text() or ""
    full_text += t
    print(f"  Page {idx+1}: {len(t):,} characters")

# Check essential technical criteria
required_phrases = [
    "10/31/2026",
    "Max Braddock",
    "Garrett Nokes",
    "Callaway Land Partners",
    "Desert Sage Ranch",
    "TM-22-500041",
    "IP-26-100288",
    "FM-26-100290",
    "4,160",
    "208",
    "58",
    "150",
    "300,000",
    "0.92",
    "4.20",
    "3.28",
    "$5,357,000",
    "$72,750",
    "CCWRD-SCC-2025-1187",
    "09/30/2026",
    "NRS 278.360",
    "December 23, 2026",
    "Book 175, Page 60",
    "NVR100000",
    "NDEP-NOT-2025-0442",
    "Capt. Emmett Roark",
    "FPB-2023-0417",
    "WRC-2024-07",
    "18,400",
    "Enterprise TAB",
    "11/18/2026"
]

print("\nVerifying presence of mandatory technical parameters in generated deliverable:")
missing = []
for phrase in required_phrases:
    if phrase.lower() in full_text.lower():
        print(f"  [PASS] Found: '{phrase}'")
    else:
        print(f"  [FAIL] Missing: '{phrase}'")
        missing.append(phrase)

if missing:
    print(f"\n[FAIL] Missing {len(missing)} required technical terms: {missing}")
    sys.exit(1)
else:
    print("\n[SUCCESS] 100% of critical technical parameters verified across generated deliverables.")

print("="*60)
print("AUDIT COMPLETE: ALL CHECKS PASSED DETERMINISTICALLY.")
print("="*60)
