import os
import docx

def verify():
    path = '/filesystem/Halbray_Backfeed_Reply.docx'
    assert os.path.exists(path), f"File not found: {path}"
    doc = docx.Document(path)
    
    text = '\n'.join([p.text for p in doc.paragraphs])
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                text += '\n' + cell.text
                
    text_lower = text.lower()

    # Exhaustive hard-constraint checklist
    required_checks = [
        ("imogen strathe", "Recipient Imogen Strathe"),
        ("halbray community solar", "Halbray Community Solar"),
        ("pxa-2024-0002", "Application PXA-2024-0002"),
        ("aln-159", "Feeder ALN-159"),
        ("july 29, 2025", "Requested Energization Date (07/29/2025)"),
        ("july 14, 2025", "Evaluation Anchor Date (07/14/2025)"),
        ("kelloway township", "Authority Having Jurisdiction (Kelloway Township)"),
        ("ep-25-0418", "Permit Number EP-25-0418"),
        ("energized before final approval", "Permit Condition (No permitted work shall be energized before final approval)"),
        ("july 24, 2025", "AHJ Inspection Date (07/24/2025)"),
        ("rtu", "RTU Reference"),
        ("poi recloser", "POI Recloser Reference"),
        ("scada/ems engineering", "SCADA/EMS Engineering Reference"),
        ("distribution protection engineering", "Distribution Protection Engineering Reference"),
        ("recloser settings", "Recloser Settings Reference"),
        ("protection coordination study", "Protection Coordination Study Reference"),
        ("backfeed switching", "Backfeed Switching Reference"),
        ("distribution operations", "Distribution Operations Reference"),
        ("switching order", "Switching Order Reference"),
        ("queue position", "Queue Position Reference"),
        ("meera vellanki", "Meera Vellanki Reference"),
        ("weekly queue reports", "Weekly Queue Reports Reference"),
        ("system impact study", "System Impact Study Reference"),
        ("interconnection studies", "Interconnection Studies Reference"),
        ("isa-halbray-field-site-3", "Interconnection Service Agreement Number")
    ]

    missing = []
    for snippet, desc in required_checks:
        if snippet not in text_lower:
            missing.append(desc)

    assert not missing, f"FAILED: Missing required elements: {missing}"
    
    print("Deterministic Verification PASSED (exit code 0): 100% of hard constraints satisfied.")
    print(f"Document path: {path}")
    print(f"Document size: {os.path.getsize(path)} bytes")

if __name__ == '__main__':
    verify()
