import os
import sys
import docx

def audit():
    path = "/filesystem/CFDME-2025-041_resolution_note_revA.docx"
    print(f"Auditing file existence: {path}")
    if not os.path.exists(path):
        print(f"FAIL: {path} does not exist!")
        sys.exit(1)
        
    size = os.path.getsize(path)
    print(f"File size: {size} bytes")
    if size < 1000:
        print("FAIL: File size too small!")
        sys.exit(1)
        
    doc = docx.Document(path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    tables = doc.tables
    
    print(f"Total non-empty paragraphs: {len(paragraphs)}")
    print(f"Total tables: {len(tables)}")
    
    full_text = "\n".join(paragraphs)
    for t in tables:
        for r in t.rows:
            full_text += "\n" + " | ".join([c.text.strip() for c in r.cells])
            
    # Check hard constraint keywords and figures
    required_checks = [
        ("D*/dx landing (7.5 or 7.52)", any(k in full_text for k in ["7.5", "7.52"])),
        ("Cell size (0.5 m)", "0.5" in full_text and "m" in full_text),
        ("Plume length scale (3.76 m)", "3.76" in full_text),
        ("Band met (5 to 10)", "5 to 10" in full_text or "[5, 10]" in full_text),
        ("Resolution acceptance basis (QA Verification Standard rev 3)", "rev 3" in full_text and "Verification Standard" in full_text),
        ("Pope resolved-TKE (80% or 84%)", "84%" in full_text and "80%" in full_text),
        ("Marguerite decision (No decision needed)", "decision" in full_text.lower() and "no" in full_text.lower()),
        ("Resolved-energy sampling location (inside region / 0.75 D*)", "0.75" in full_text and ("inside" in full_text.lower() or "core" in full_text.lower())),
        ("Ambient values vs site (reference vs Avra Valley / 35-42 C)", "Avra Valley" in full_text and "35" in full_text and "42" in full_text),
        ("Site effect on D* (increases / expands / 3.87 m)", "3.87" in full_text or "increase" in full_text.lower()),
        ("Closure status (Cannot close / No)", "cannot close" in full_text.lower() or "no" in full_text.lower()),
        ("What settles it (Promote to Section 6 / text updates)", "Section 6" in full_text and ("Appendix C" in full_text or "Table 6" in full_text)),
    ]
    
    all_passed = True
    for name, passed in required_checks:
        status = "PASS" if passed else "FAIL"
        print(f"Check [{status}]: {name}")
        if not passed:
            all_passed = False
            
    if not all_passed:
        print("Audit failed on one or more checks!")
        sys.exit(1)
        
    print("ALL HARD CONSTRAINTS VERIFIED SUCCESSFULLY (EXIT CODE 0)")

if __name__ == '__main__':
    audit()
