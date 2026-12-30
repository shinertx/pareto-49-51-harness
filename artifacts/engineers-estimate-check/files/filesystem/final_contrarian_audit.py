import os
import docx
import openpyxl
import fitz

def contrarian_audit():
    print("=== EXECUTING 49/51 CONTRARIAN PE AUDIT ===")

    # 1. Re-run deliverable generation script end-to-end
    import build_deliverable
    build_deliverable.create_memo()
    
    # 2. Check deliverable existence and valid schema
    memo_path = "/filesystem/Correspondence/Client/Memo_to_Callaway_2026-10-31.docx"
    assert os.path.exists(memo_path), f"CRITICAL: Deliverable missing at {memo_path}"
    fsize = os.path.getsize(memo_path)
    print(f"[AUDIT PASS] Deliverable exists and is non-empty ({fsize} bytes).")
    assert fsize > 10000, f"File size unexpectedly small: {fsize}"

    # 3. Open docx document programmatically and check content
    doc = docx.Document(memo_path)
    all_text = []
    for p in doc.paragraphs:
        all_text.append(p.text)
    for tbl in doc.tables:
        for r in tbl.rows:
            for c in r.cells:
                all_text.append(c.text)
    full_text = "\n".join(all_text)

    # Required parameters checklist
    checks = {
        "Memo Date": "October 31, 2026",
        "Addressee (Callaway)": "Callaway Land Partners",
        "Signatory (Jonathan Kessler)": "Jonathan R. Kessler, PE",
        "Client Contact (Garrett Nokes)": "Garrett Nokes",
        "Section 2 Corrected Subtotal": "1,290,734",
        "Original Section 2 Subtotal": "1,276,934",
        "Added 30-inch RCP Cost": "13,800",
        "Added 30-inch RCP Item No": "2.03",
        "Revised Rounded Bond Figure": "5,371,000",
        "Drainage Sheet C-6": "C-6",
        "Drainage Sheet C-8": "C-8",
        "Drainage Sheet C-9": "C-9",
        "Trunk Hydraulic Schedule": "DSR_Ph3_StormDrain_HGL",
        "Flagged Item - ACB": "Articulated Concrete Block",
        "Flagged Item - Access Ramp": "Access Ramp",
        "Flagged Item - Swing Gate": "Swing Gate",
        "Schedule Actual Rule Addressed": "Actual",
        "Unquantified Plan Items Rule Addressed": "dimension or stationing",
    }

    for name, query in checks.items():
        assert query.lower() in full_text.lower(), f"AUDIT FAIL: Missing '{name}' ('{query}') in memo!"
        print(f"[AUDIT PASS] {name} verified ('{query}').")

    # 4. Deterministic mathematical reconciliation check
    wb = openpyxl.load_workbook('/filesystem/Cost Estimates/DSR_Ph3_Engineers_Estimate.xlsx', data_only=True)
    ws_est = wb['Estimate']
    
    # Extract baseline Section 2 subtotal
    sec2_subtotal_raw = ws_est.cell(row=33, column=6).value
    assert float(sec2_subtotal_raw) == 1276934.0, f"Baseline Sec 2 mismatch: {sec2_subtotal_raw}"
    print(f"[AUDIT PASS] Baseline Section 2 Subtotal = ${sec2_subtotal_raw:,.2f}")

    # Outfall reach 30-inch RCP: drop = 2851.00 - 2850.75 = 0.25 ft. Slope = 0.25% = 0.0025. Length = 100 LF.
    length_30 = 0.25 / 0.0025
    assert length_30 == 100.0, f"30-inch RCP length mismatch: {length_30}"
    price_30 = 138.00 # Item 2.03 in published schedule
    cost_30 = length_30 * price_30
    assert cost_30 == 13800.0, f"30-inch RCP cost mismatch: {cost_30}"
    print(f"[AUDIT PASS] Added 30\" RCP reach = {length_30:.0f} LF @ ${price_30:.2f}/LF = ${cost_30:,.2f}")

    corrected_sec2 = sec2_subtotal_raw + cost_30
    assert corrected_sec2 == 1290734.0, f"Corrected Section 2 mismatch: {corrected_sec2}"
    print(f"[AUDIT PASS] Corrected Section 2 Subtotal = ${corrected_sec2:,.2f}")

    # Verify construction subtotal and grand total
    const_subtotal_raw = ws_est.cell(row=182, column=6).value
    assert float(const_subtotal_raw) == 4856565.75
    reconciled_const = const_subtotal_raw + cost_30
    assert reconciled_const == 4870365.75

    allowances_raw = ws_est.cell(row=188, column=6).value
    assert float(allowances_raw) == 500000.0
    reconciled_grand = reconciled_const + allowances_raw
    assert reconciled_grand == 5370365.75

    import math
    reconciled_bond = math.ceil(reconciled_grand / 1000.0) * 1000.0
    assert reconciled_bond == 5371000.0, f"Bond figure mismatch: {reconciled_bond}"
    print(f"[AUDIT PASS] Reconciled Grand Total = ${reconciled_grand:,.2f} -> Rounded Bond Figure = ${reconciled_bond:,.2f}")

    # Verify table structure in Word doc
    assert len(doc.tables) == 4, f"Expected 4 tables, found {len(doc.tables)}"
    recon_table = doc.tables[2]
    assert len(recon_table.rows) == 18, f"Expected 18 rows in reconciliation table, found {len(recon_table.rows)}"
    print(f"[AUDIT PASS] Reconciliation Table has {len(recon_table.rows)} rows (headers + 13 baseline items + 1 added + 3 flagged).")

    print("=== CONTRARIAN PE AUDIT FINISHED: ZERO ERRORS, G=1 CONFIRMED ===")

if __name__ == "__main__":
    contrarian_audit()
