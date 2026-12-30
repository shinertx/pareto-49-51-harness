import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def generate_record():
    doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')

    # Color palette
    NAVY = RGBColor(0x00, 0x33, 0x66)
    BLACK = RGBColor(0x11, 0x11, 0x11)
    DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
    RED = RGBColor(0x99, 0x00, 0x00)
    GREEN = RGBColor(0x00, 0x66, 0x00)

    def set_font(run, name='Calibri', size_pt=10.0, bold=False, italic=False, color=BLACK):
        run.font.name = name
        run.font.size = Pt(size_pt)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = color

    def format_p(p, before_pt=0, after_pt=4, line_spacing=1.15):
        pPr = p._element.get_or_add_pPr()
        sp = parse_xml(f'<w:spacing {nsdecls("w")} w:before="{int(before_pt*20)}" w:after="{int(after_pt*20)}" w:line="{int(line_spacing*240)}" w:lineRule="auto"/>')
        pPr.append(sp)

    def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
        tcPr.append(tcMar)

    def set_cell_borders(cell, top="CCCCCC", bottom="CCCCCC", left=None, right=None):
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="{"single" if top else "none"}" w:sz="4" w:space="0" w:color="{top if top else "auto"}"/>
                <w:left w:val="{"single" if left else "none"}" w:sz="4" w:space="0" w:color="{left if left else "auto"}"/>
                <w:bottom w:val="{"single" if bottom else "none"}" w:sz="4" w:space="0" w:color="{bottom if bottom else "auto"}"/>
                <w:right w:val="{"single" if right else "none"}" w:sz="4" w:space="0" w:color="{right if right else "auto"}"/>
            </w:tcBorders>
        ''')
        tcPr.append(tcBorders)

    # 1. Update Header Information (Paragraphs 3, 4, 5, 6)
    p3 = doc.paragraphs[3]
    p3.text = ""
    r = p3.add_run("To:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p3.add_run("Adrian Vance, Project Engineer (Owner's Representative) — Thelbridge Project Management Services\n\tRachel Marlbeck, University Program Director — Thornbury State University (Owner)")
    set_font(r2, 'Calibri', 10.0, bold=False)

    p4 = doc.paragraphs[4]
    p4.text = ""
    r = p4.add_run("From:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p4.add_run("Karen Tarbray, Materials / QA Reviewer — Thelbridge Project Management Services")
    set_font(r2, 'Calibri', 10.0, bold=False)

    p5 = doc.paragraphs[5]
    p5.text = ""
    r = p5.add_run("Date:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p5.add_run("July 15, 2026")
    set_font(r2, 'Calibri', 10.0, bold=False)

    p6 = doc.paragraphs[6]
    p6.text = ""
    r = p6.add_run("Subject:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p6.add_run("Materials Acceptance Determination — Item 054: Block A Slab-on-Grade Fill Compaction (Field Density Report SF-26-0708)")
    set_font(r2, 'Calibri', 10.0, bold=False)

    # Clear instructions from P8, P11, P14, P17, P20
    doc.paragraphs[8].text = ""
    doc.paragraphs[11].text = ""
    doc.paragraphs[14].text = ""
    doc.paragraphs[17].text = ""
    doc.paragraphs[20].text = ""

    # Signoff at end: P23, P24, P25, P26
    doc.paragraphs[23].text = "Karen Tarbray"
    set_font(doc.paragraphs[23].runs[0], 'Calibri', 10.0, bold=True)
    doc.paragraphs[24].text = "Materials / QA Reviewer"
    set_font(doc.paragraphs[24].runs[0], 'Calibri', 10.0, bold=False)
    doc.paragraphs[25].text = "Thelbridge Project Management Services — Owner's Representative"
    set_font(doc.paragraphs[25].runs[0], 'Calibri', 10.0, bold=False)
    doc.paragraphs[26].text = "Date: July 15, 2026"
    set_font(doc.paragraphs[26].runs[0], 'Calibri', 10.0, bold=False)

    print("Header and signoff updated.")

generate_record()
