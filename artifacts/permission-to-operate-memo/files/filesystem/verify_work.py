import os
import docx

def verify():
    path = "/filesystem/Corwyn_PTO_Memo.docx"
    assert os.path.exists(path), f"File not found: {path}"
    
    doc = docx.Document(path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    tables = doc.tables
    
    full_text = "\n".join(paragraphs)
    for t in tables:
        for row in t.rows:
            full_text += "\n" + " | ".join([c.text.strip().replace("\n", " ") for c in row.cells])
            
    print(f"Total paragraphs: {len(paragraphs)}")
    print(f"Total tables: {len(tables)}")
    print(f"Total text length: {len(full_text)} characters")
    
    # Required checks
    checks = [
        ("Lena Kovalchuk", "Lena Kovalchuk" in full_text),
        ("Corwyn Office Complex PV", "Corwyn Office Complex PV" in full_text),
        ("PXA-2023-0629", "PXA-2023-0629" in full_text),
        ("08/04/2025", "08/04/2025" in full_text),
        ("07/14/2025", "07/14/2025" in full_text),
        ("P.E. Sign-off", "Reviewing Engineer, P.E." in full_text or "P.E." in full_text),
        ("Clear Determination (Cannot Issue/Hold)", any(w in full_text.lower() for w in ["cannot issue", "hold", "refuse"])),
        ("RTU / Recloser separate review exclusion", "SCADA/EMS Engineering" in full_text and "Distribution Protection Engineering" in full_text),
        ("Protection coordination study exclusion", "coordination study" in full_text.lower()),
        ("Queue position exclusion", "Meera Vellanki" in full_text and "queue" in full_text.lower()),
        ("System impact study exclusion", "Ivo Grantham" in full_text and "DER Planning Group" in full_text),
        ("Deficiencies identified", "TCS-02" in full_text and "UPS" in full_text and "DPS-07" in full_text),
        ("What it rests on", "rests on" in full_text.lower() or "technical" in full_text.lower()),
        ("What has to be done & by whom", "done" in full_text.lower() and "whom" in full_text.lower() or "Responsible Party" in full_text),
        ("Whether done before 08/04/2025", "before" in full_text.lower() and "08/04/2025" in full_text),
    ]
    
    all_passed = True
    for label, passed in checks:
        print(f"[{'PASS' if passed else 'FAIL'}] {label}")
        if not passed:
            all_passed = False
            
    assert all_passed, "Verification failed on one or more checks!"
    print("\nALL VERIFICATION CHECKS PASSED DETERMINISTICALLY!")

if __name__ == "__main__":
    verify()
