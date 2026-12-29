import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')

print("Loaded template successfully, paragraph count:", len(doc.paragraphs))
