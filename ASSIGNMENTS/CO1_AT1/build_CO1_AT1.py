import os
import sys

HANDOFF = r"C:\Users\vijay\Downloads\CSA5105_Assignment1_Antigravity_Handoff"
BASE_DIR = r"S:\Cryptography\ASSIGNMENTS\CO1_AT1"
os.chdir(BASE_DIR)
sys.path.insert(0, BASE_DIR)

with open(os.path.join(HANDOFF, "build_tasks1_6_a4.py"), "r", encoding="utf-8") as f:
    src = f.read()

# Cut off the save/libreoffice block at the end of Tasks 1-6
marker = "# 5. SAVE DOCX, RENDER PDF + PAGE PNGS + CONTACT SHEET"
idx = src.find(marker)
if idx == -1:
    raise RuntimeError("Could not find save marker in build_tasks1_6_a4.py")
src = src[:idx]

# Strip unused pypdfium2 import (only needed for LibreOffice preview)
src = src.replace("import pypdfium2 as pdfium", "")

# Update output paths, headers, and title for full Tasks 1-12 CO1_AT1
src = src.replace(
    'OUT_PATH = "output/CSA5105_Assignment1_Tasks1_to_6_A4.docx"',
    'OUT_PATH = "./CO1_AT1.docx"',
)
src = src.replace(
    'Assignment 1 (Tasks 1 to 6)',
    'Assignment 1 (CO1_AT1 — Tasks 1 to 12)',
)
src = src.replace(
    '(TASKS 1 TO 6)',
    '(CO1_AT1 — TASKS 1 TO 12)',
)
src = src.replace(
    'Tasks 1 to 6 (Task 1: 4M, Task 2: 3M, Task 3: 5M, Task 4: 4M, Task 5: 5M, Task 6: 4M) — Subtotal: 25 Marks',
    'Tasks 1 to 12 (Complete Assignment 1 — Subtotal: 42 Marks + Day-4 Design Challenge: 8 Marks = 50 Marks Total)',
)

# Execute Tasks 1-6 into namespace
ns = {}
exec(compile(src, "build_tasks1_6_a4.py", "exec"), ns)

# Append Tasks 7-12
from tasks_7_to_12 import append_tasks_7_to_12
append_tasks_7_to_12(
    ns["doc"],
    ns["add_main_heading"],
    ns["add_side_heading"],
    ns["add_body"],
    ns["add_bullet"],
    ns["add_numbered"],
    ns["add_bordered_table"],
    ns["set_run_font"],
    BASE_DIR,
)

out_file = os.path.join(BASE_DIR, "CO1_AT1.docx")
ns["doc"].save(out_file)
print(f"SUCCESS: Saved {out_file} ({os.path.getsize(out_file):,} bytes)")
