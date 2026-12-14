from pathlib import Path

path = Path("app_dashboard_draft.py")
lines = path.read_text(encoding="utf-8").splitlines(keepends=True)

# Find the existing validation and AI sections.
safety_index = next(
    (i for i, line in enumerate(lines)
     if line.strip() == "with tab_safety:"),
    None
)

ai_index = next(
    (i for i, line in enumerate(lines)
     if "# 11. EVIDENCE-GROUNDED AI ASSESSMENT" in line),
    None
)

medication_index = next(
    (i for i, line in enumerate(lines)
     if line.strip() == "with tab_medication:"),
    None
)

if None in (safety_index, ai_index, medication_index):
    raise SystemExit(
        "ERROR: Could not locate all required sections. "
        "No changes were made."
    )

if not (safety_index < ai_index < medication_index):
    raise SystemExit(
        "ERROR: Section order is unexpected. No changes were made."
    )

# Move clinical validation from Safety Review to Clinical Assessment.
lines[safety_index] = lines[safety_index].replace(
    "with tab_safety:",
    "with tab_assessment:",
    1
)

# Rebuild the file, adding a proper Safety Review section.
prefix = lines[:ai_index]

safety_section = [
    "\n",
    "with tab_safety:\n",
    "    section_heading('10. Clinical Safety Review')\n",
    "\n",
    "    st.info(\n",
    "        'This section explains the safety boundaries of the '\n",
    "        'T2D-EviGuide research prototype.'\n",
    "    )\n",
    "\n",
    "    st.markdown('#### Safety and Clinical Limitations')\n",
    "\n",
    "    st.markdown(\n",
    "        '- The application does not provide an autonomous diagnosis.\\n'\n",
    "        '- AI-generated interpretations require clinician review.\\n'\n",
    "        '- Laboratory findings require appropriate clinical interpretation.\\n'\n",
    "        '- Evidence matching does not establish clinical accuracy.\\n'\n",
    "        '- The application does not prescribe or recommend medication changes.'\n",
    "    )\n",
    "\n",
    "    st.caption(\n",
    "        'This prototype is not clinically validated and is intended '\n",
    "        'for academic research and evidence-support demonstration.'\n",
    "    )\n",
    "\n",
    "\n",
    "with tab_evidence:\n",
]

# Put the complete AI assessment and PDF download inside AI & Evidence.
ai_section = lines[ai_index:medication_index]

indented_ai_section = [
    ("    " + line if line.strip() else line)
    for line in ai_section
]

# Preserve the Medication Review section and everything after it.
suffix = lines[medication_index:]

updated_lines = (
    prefix
    + safety_section
    + indented_ai_section
    + suffix
)

path.write_text("".join(updated_lines), encoding="utf-8")

print("SUCCESS: Dashboard tab structure updated.")
print("Clinical validation -> Clinical Assessment")
print("Safety information -> Safety Review")
print("AI assessment and PDF -> AI & Evidence")
print("Medication Review -> Preserved")
