import docx
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')
t = doc.add_table(rows=2, cols=2)
# test shading
shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="003366"/>')
t.cell(0, 0)._tc.get_or_add_tcPr().append(shd)
print("Table test passed")
