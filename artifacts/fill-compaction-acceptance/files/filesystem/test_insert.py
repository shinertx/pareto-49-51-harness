import docx

doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')
p7 = doc.paragraphs[7] # '1.  PURPOSE'
p8 = doc.paragraphs[8] # instruction

# Insert paragraph before p8
new_p = p8.insert_paragraph_before("This is inserted before p8.")
print("p8 text:", p8.text)
print("new_p text:", new_p.text)
print("All paragraphs:")
for i, p in enumerate(doc.paragraphs[:12]):
    print(f"{i}: {repr(p.text)}")
