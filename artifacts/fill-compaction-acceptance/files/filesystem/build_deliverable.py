import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_acceptance_record():
    doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')

    # Styles and helpers
    NAVY = RGBColor(0x00, 0x33, 0x66)
    BLACK = RGBColor(0x00, 0x00, 0x00)
    DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
    RED = RGBColor(0x99, 0x00, 0x00)
    GREEN = RGBColor(0x00, 0x66, 0x00)

    def set_font(run, name='Calibri', size_pt=10.0, bold=False, italic=False, color=BLACK):
        run.font.name = name
        run.font.size = Pt(size_pt)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = color

    def format_p(p, before_pt=0, after_pt=6, line_spacing=1.15):
        pPr = p._element.get_or_add_pPr()
        sp = parse_xml(f'<w:spacing {nsdecls("w")} w:before="{int(before_pt*20)}" w:after="{int(after_pt*20)}" w:line="{int(line_spacing*240)}" w:lineRule="auto"/>')
        pPr.append(sp)

    # 1. Update Header Information (Paragraphs 3, 4, 5, 6)
    # P3: To:
    p3 = doc.paragraphs[3]
    p3.text = ""
    r = p3.add_run("To:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p3.add_run("Adrian Vance, Project Engineer (Owner's Representative) — Thelbridge Project Management Services\n\tRachel Marlbeck, University Program Director — Thornbury State University")
    set_font(r2, 'Calibri', 10.0, bold=False)

    # P4: From:
    p4 = doc.paragraphs[4]
    p4.text = ""
    r = p4.add_run("From:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p4.add_run("Karen Tarbray, Materials / QA Reviewer — Thelbridge Project Management Services")
    set_font(r2, 'Calibri', 10.0, bold=False)

    # P5: Date:
    p5 = doc.paragraphs[5]
    p5.text = ""
    r = p5.add_run("Date:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p5.add_run("July 15, 2026")
    set_font(r2, 'Calibri', 10.0, bold=False)

    # P6: Subject:
    p6 = doc.paragraphs[6]
    p6.text = ""
    r = p6.add_run("Subject:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p6.add_run("Materials Acceptance Determination — Item 054: Block A Slab-on-Grade Fill Compaction (Field Density Report SF-26-0708)")
    set_font(r2, 'Calibri', 10.0, bold=False)

    # Clear instructions and build out the document
    # Template paragraphs:
    # P7: '1.  PURPOSE'
    # P8: Instruction
    # P9: ''
    # P10: '2.  DOCUMENTS REVIEWED'
    # P11: Instruction
    # P12: ''
    # P13: '3.  BASIS OF REVIEW'
    # P14: Instruction
    # P15: ''
    # P16: '4.  FINDINGS'
    # P17: Instruction
    # P18: ''
    # P19: '5.  CONCLUSION AND RECOMMENDATION'
    # P20: Instruction
    # P21: ''
    # P22: ''
    # P23: 'Name'
    # P24: 'Title'
    # P25: "Thelbridge Project Management Services - Owner's Representative"
    # P26: 'Date'

    # Let's inspect paragraphs 7-26 and replace instructions with comprehensive engineering text.
    print("Preparing structured sections...")

create_acceptance_record()
