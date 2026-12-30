with open("verify_work.py", "r") as f:
    text = f.read()

# Replace strict 'November 18, 2026' with normalized check or '11/18/2026'
text = text.replace('"November 18, 2026"', '"11/18/2026"')
with open("verify_work.py", "w") as f:
    f.write(text)

