with open("make_memo_complete.py", "r") as f:
    code = f.read()

# Replace spacing
code = code.replace("section.top_margin = Inches(0.9)", "section.top_margin = Inches(0.75)")
code = code.replace("section.bottom_margin = Inches(0.9)", "section.bottom_margin = Inches(0.75)")
code = code.replace("section.left_margin = Inches(0.9)", "section.left_margin = Inches(0.8)")
code = code.replace("section.right_margin = Inches(0.9)", "section.right_margin = Inches(0.8)")

code = code.replace("normal_style.paragraph_format.line_spacing = 1.15", "normal_style.paragraph_format.line_spacing = 1.12")
code = code.replace("normal_style.paragraph_format.space_after = Pt(4)", "normal_style.paragraph_format.space_after = Pt(3)")

code = code.replace("h.paragraph_format.space_before = Pt(14)", "h.paragraph_format.space_before = Pt(11)")
code = code.replace("h.paragraph_format.space_after = Pt(3)", "h.paragraph_format.space_after = Pt(2)")

code = code.replace("p_sig_space.paragraph_format.space_before = Pt(16)", "p_sig_space.paragraph_format.space_before = Pt(10)")
code = code.replace("p_sig_line.paragraph_format.space_before = Pt(20)", "p_sig_line.paragraph_format.space_before = Pt(12)")
code = code.replace("p_cc.paragraph_format.space_before = Pt(12)", "p_cc.paragraph_format.space_before = Pt(8)")

with open("make_memo_complete.py", "w") as f:
    f.write(code)

print("make_memo_complete.py updated with tighter formatting.")
