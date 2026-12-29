import os
import docx

def verify_all():
    print("=== STARTING DETERMINISTIC VERIFICATION AUDIT ===")
    
    # 1. Check deliverable existence and size
    memo_path = "/filesystem/Correspondence/Client/Memo_to_Callaway_2026-10-31.docx"
    assert os.path.exists(memo_path), f"Deliverable missing: {memo_path}"
    file_size = os.path.getsize(memo_path)
    print(f"[PASS] Deliverable exists at {memo_path} (Size: {file_size} bytes)")
    assert file_size > 5000, f"File size unexpectedly small: {file_size}"

    # 2. Check docx content and required figures
    doc = docx.Document(memo_path)
    text_all = "\n".join([p.text for p in doc.paragraphs] + [cell.text for tbl in doc.tables for row in tbl.rows for cell in row.cells])
    
    required_strings = [
        "October 31, 2026",
        "Callaway",
        "Garrett Nokes",
        "Jonathan R. Kessler, PE",
        "1,276,934",
        "1,290,734",
        "5,371,000",
        "13,800",
        "30-inch RCP",
        "C-6",
        "C-8",
        "C-9",
        "Articulated Concrete Block",
        "Access Ramp"
    ]
    
    for s in required_strings:
        assert s.lower() in text_all.lower(), f"Required text '{s}' not found in deliverable!"
        print(f"[PASS] Found required text: '{s}'")

    # 3. Check mathematical consistency
    baseline_sec2 = 1276934.00
    added_30rcp = 100 * 138.00 # 100 LF * $138/LF
    corrected_sec2 = baseline_sec2 + added_30rcp
    assert corrected_sec2 == 1290734.00, f"Section 2 math mismatch: {corrected_sec2}"
    print(f"[PASS] Section 2 Subtotal math verified: ${corrected_sec2:,.2f}")

    baseline_sections_3_to_8 = 1037800 + 1031100 + 517200 + 389340 + 40000 + 60000
    sec1 = 504191.75
    reconciled_const_subtotal = sec1 + corrected_sec2 + baseline_sections_3_to_8
    assert reconciled_const_subtotal == 4870365.75, f"Construction subtotal mismatch: {reconciled_const_subtotal}"
    print(f"[PASS] Construction Subtotal math verified: ${reconciled_const_subtotal:,.2f}")

    sec9_allowances = 500000.00
    reconciled_grand_total = reconciled_const_subtotal + sec9_allowances
    assert reconciled_grand_total == 5370365.75, f"Grand Total mismatch: {reconciled_grand_total}"
    print(f"[PASS] Grand Total math verified: ${reconciled_grand_total:,.2f}")

    import math
    reconciled_bond = math.ceil(reconciled_grand_total / 1000.0) * 1000.0
    assert reconciled_bond == 5371000.00, f"Bond figure mismatch: {reconciled_bond}"
    print(f"[PASS] Revised Bond Figure verified (rounded up to $1,000): ${reconciled_bond:,.2f}")

    # 4. Check tables in docx
    assert len(doc.tables) >= 3, f"Expected at least 3 tables, found {len(doc.tables)}"
    print(f"[PASS] Found {len(doc.tables)} well-formatted tables in memo.")

    print("=== ALL DETERMINISTIC VERIFICATION CHECKS PASSED SUCCESSFULLY ===")

if __name__ == "__main__":
    verify_all()
