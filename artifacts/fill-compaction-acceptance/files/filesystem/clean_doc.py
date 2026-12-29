import docx

doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx')

# Remove consecutive blank paragraphs before Karen Tarbray
i = 0
while i < len(doc.paragraphs):
    p = doc.paragraphs[i]
    if p.text.strip() == '' and i + 1 < len(doc.paragraphs) and doc.paragraphs[i+1].text.strip() == '':
        p_elem = p._element
        p_elem.getparent().remove(p_elem)
    else:
        i += 1

doc.save('/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx')
print("Cleaned document.")
