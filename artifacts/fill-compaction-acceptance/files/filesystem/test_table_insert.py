import docx

doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')
p = doc.paragraphs[8]
# Create table
table = doc.add_table(rows=2, cols=2)
# Move table before p
p._element.addprevious(table._element)
print("Table moved before p successfully!")
