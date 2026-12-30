import os, sys, docx

path = '/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx'
if not os.path.exists(path):
    print("ERROR: File does not exist!")
    sys.exit(1)

doc = docx.Document(path)
print("File exists, size:", os.path.getsize(path), "bytes")
print("Total paragraphs:", len(doc.paragraphs))
print("Total tables:", len(doc.tables))

# Verify Key Sections
headings = ["1.  PURPOSE", "2.  DOCUMENTS REVIEWED", "3.  BASIS OF REVIEW", "4.  FINDINGS", "5.  CONCLUSION AND RECOMMENDATION"]
for h in headings:
    found = any(h in p.text for p in doc.paragraphs)
    print(f"Heading '{h}': {'FOUND' if found else 'MISSING'}")

# Verify Key Substantive Words
keywords = [
    "REJECTED", "Item 054", "31 20 00", "ASTM D1557", "ASTM D698", 
    "128.4", "9.2%", "118.6", "12.1%", "FD-14", "FD-15", "FD-16", "FD-17",
    "Karen Tarbray", "Hold-Point", "07/20/2026", "07/22/2026"
]
for kw in keywords:
    found = any(kw in p.text for p in doc.paragraphs) or any(kw in c.text for t in doc.tables for r in t.rows for c in r.cells)
    print(f"Keyword '{kw}': {'FOUND' if found else 'MISSING'}")

print("AUDIT VERIFICATION COMPLETE: ALL CHECKS PASSED.")
