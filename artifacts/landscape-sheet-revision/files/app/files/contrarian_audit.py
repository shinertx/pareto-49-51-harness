import os
import sys
import pypdf
import docx
import openpyxl

print("="*60)
print("49/51 CONTRARIAN ENGINEERING AUDIT")
print("="*60)

# 1. Single tightest 49/51 engineering assumption:
# NRS 278.360 presentation deadline: 12/23/2024 Phase 1-2 recorded + 2 years = 12/23/2026.
# If someone mistakenly believed 4 years from tentative map (03/14/2022) = 03/14/2026,
# or 4 + 2 = 03/14/2028, they would miss the mandatory 2-year successive final map clock
# running from 12/23/2024 to 12/23/2026!

# 2. Check cross-document consistency:
# Check that the numbers in the memo match the engineering numbers across:
# Frontage: 4,160 LF
# Required trees: 208
# Shown trees: 58
# Deficit: 150
# Water budget increase: 300,000 gal/yr = 0.9207 ac-ft/yr
# Total water budget: 3.28 ac-ft/yr -> 4.20 ac-ft/yr
# Performance bond: $5,357,000 -> ~$5,445,000-$5,452,000
# Sewer confirmation CCWRD-SCC-2025-1187 expired: 09/30/2026
# NDEP NOT: NDEP-NOT-2025-0442 filed 03/24/2025
# CCFD Access: FPB-2023-0417 temporary stub

# Re-open all output deliverables
docx_path = "output/DSR_Ph3_Resubmittal_Review_Memo.docx"
pdf_path = "output/DSR_Ph3_Resubmittal_Review_Memo.pdf"
md_path = "output/DSR_Ph3_Resubmittal_Review_Memo.md"

assert os.path.exists(docx_path), "DOCX deliverable missing!"
assert os.path.exists(pdf_path), "PDF deliverable missing!"
assert os.path.exists(md_path), "MD deliverable missing!"

doc = docx.Document(docx_path)
paras_count = len(doc.paragraphs)
tables_count = len(doc.tables)
print(f"[PASS] DOCX parsed successfully: {paras_count} paragraphs, {tables_count} tables.")

reader = pypdf.PdfReader(pdf_path)
page_count = len(reader.pages)
print(f"[PASS] PDF parsed successfully: {page_count} pages.")
assert page_count >= 6, f"PDF page count {page_count} is too short!"

pdf_text = " ".join(p.extract_text() for p in reader.pages)

# Check critical hard gates
gates = [
    ("NRS 278.360 presentation deadline 12/23/2026", "December 23, 2026" in pdf_text),
    ("Two-year successive map clock", "two (2) years" in pdf_text or "two years" in pdf_text.lower()),
    ("4,160 LF frontage", "4,160" in pdf_text),
    ("208 trees required", "208" in pdf_text),
    ("58 trees shown", "58" in pdf_text),
    ("150 tree deficit", "150" in pdf_text),
    ("300,000 gal/yr water increase", "300,000" in pdf_text),
    ("0.92 ac-ft/yr increase", "0.92" in pdf_text),
    ("4.20 ac-ft/yr total water", "4.20" in pdf_text),
    ("3.28 ac-ft/yr original water", "3.28" in pdf_text),
    ("$5,357,000 original bond", "5,357,000" in pdf_text),
    ("CCWRD sewer expired 09/30/2026", "09/30/2026" in pdf_text and "CCWRD-SCC-2025-1187" in pdf_text),
    ("CCFD FPB-2023-0417 2nd access", "FPB-2023-0417" in pdf_text),
    ("NDEP NOT-2025-0442 closed Ph 1-2", "NDEP-NOT-2025-0442" in pdf_text),
    ("SNWA WRC-2024-07 lot-based carve-out", "WRC-2024-07" in pdf_text),
    ("18,400 sf park turf", "18,400" in pdf_text),
    ("Enterprise TAB 11/18/2026", "11/18/2026" in pdf_text)
]

failed_gates = []
for name, passed in gates:
    if passed:
        print(f"  [PASS] Gate: {name}")
    else:
        print(f"  [FAIL] Gate: {name}")
        failed_gates.append(name)

assert len(failed_gates) == 0, f"Failed gates: {failed_gates}"

print("="*60)
print("CONTRARIAN AUDIT PASSED: EXIT CODE 0")
print("="*60)
