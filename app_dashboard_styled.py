import streamlit as st
import matplotlib.pyplot as plt

from clinical_validation import validate_patient_data
from clinical_assessment import generate_risk_assessment
from evidence_verifier import verify_assessment
from backend.report_generator import generate_assessment_pdf


def section_heading(title):
    st.markdown(f"<h3 class='clinical-section-heading'>{title}</h3>", unsafe_allow_html=True)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="T2D-EviGuide",
    page_icon="T",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
/* =========================================================
   T2D-EviGuide — clean, readable clinical interface
   ========================================================= */
:root {
    --page-bg: #F4F7FB;
    --surface: #FFFFFF;
    --navy: #17365D;
    --blue: #1769AA;
    --blue-dark: #124B78;
    --text: #24364B;
    --muted: #5C6F82;
    --border: #D8E2EC;
    --soft-blue: #EAF3FA;
    --focus: rgba(23, 105, 170, 0.18);
}

/* Typography and page foundation */
html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: "Segoe UI", "Inter", "Roboto", Arial, sans-serif !important;
    color: var(--text);
}
[data-testid="stAppViewContainer"] {
    background: var(--page-bg);
}
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stCaptionContainer"],
.stText,
label {
    color: var(--text) !important;
    line-height: 1.58 !important;
}
[data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
    font-size: 0.88rem !important;
}
.block-container {
    max-width: 1460px;
    padding-top: 1.6rem;
    padding-bottom: 2.8rem;
}

/* Heading hierarchy */
h1, h2, h3, h4, h5, h6 {
    color: var(--navy) !important;
    font-family: "Segoe UI", "Inter", "Roboto", Arial, sans-serif !important;
    letter-spacing: -0.018em;
}
h1 { font-size: 2rem !important; font-weight: 750 !important; }
h2 { font-size: 1.55rem !important; font-weight: 720 !important; }
h3 { font-size: 1.22rem !important; font-weight: 700 !important; }
h4 { font-size: 1.04rem !important; font-weight: 680 !important; }

/* Form labels and controls */
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
.stSelectbox label,
.stNumberInput label,
.stTextInput label,
.stTextArea label,
.stDateInput label,
.stRadio label,
.stCheckbox label {
    color: #263F59 !important;
    font-size: 0.91rem !important;
    font-weight: 650 !important;
}
input, textarea, [data-baseweb="select"] > div {
    font-family: inherit !important;
    font-size: 0.94rem !important;
}
[data-baseweb="input"] > div,
[data-baseweb="textarea"] > div,
[data-baseweb="select"] > div {
    border-color: #C9D6E2 !important;
    border-radius: 8px !important;
    background: #FFFFFF !important;
}
[data-baseweb="input"] > div:focus-within,
[data-baseweb="textarea"] > div:focus-within,
[data-baseweb="select"] > div:focus-within {
    border-color: var(--blue) !important;
    box-shadow: 0 0 0 3px var(--focus) !important;
}

/* Tabs */
[data-testid="stTabs"] [role="tablist"] {
    gap: 0.35rem;
    border-bottom: 1px solid var(--border);
}
[data-testid="stTabs"] button[role="tab"] {
    color: #425B73 !important;
    font-weight: 650 !important;
    font-size: 0.91rem !important;
    padding: 0.72rem 1rem !important;
    border-radius: 8px 8px 0 0;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: var(--blue-dark) !important;
    background: var(--soft-blue) !important;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    border-radius: 8px !important;
    font-weight: 680 !important;
    font-size: 0.94rem !important;
    min-height: 2.65rem;
    padding: 0.55rem 1.1rem !important;
    border: 1px solid #1769AA !important;
    transition: background 0.15s ease, box-shadow 0.15s ease;
}
.stButton > button[kind="primary"],
.stDownloadButton > button {
    background: #1769AA !important;
    color: #FFFFFF !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover {
    box-shadow: 0 3px 10px rgba(23, 76, 120, 0.16);
    filter: brightness(0.96);
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #EDF3F8;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: var(--navy) !important;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #30485F !important;
}

/* Content panels and data displays */
[data-testid="stExpander"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
}
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    border: 1px solid var(--border);
    border-radius: 8px;
    overflow: hidden;
}
hr {
    border-color: var(--border) !important;
}
[data-testid="stAlert"] {
    border-radius: 9px;
}

/* Links and keyboard focus */
a {
    color: #145F99 !important;
    font-weight: 600;
}
*:focus-visible {
    outline: 2px solid #1769AA !important;
    outline-offset: 2px !important;
}

/* Keep layout comfortable on smaller screens */
@media (max-width: 900px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
    h1 { font-size: 1.7rem !important; }
    [data-testid="stTabs"] button[role="tab"] {
        font-size: 0.82rem !important;
        padding: 0.55rem 0.65rem !important;
    }
}
</style>
""")

# ============================================================
# SIDEBAR
# ============================================================

uploaded_reports = []

with st.sidebar:
    st.title("Clinical Workspace")
    st.caption("Patient documents and medication information")
    st.markdown("### Clinical Documents")

    uploaded_files = st.file_uploader(
        "Upload reports",
        type=["pdf", "docx", "txt", "csv", "jpg", "jpeg", "png"],
        accept_multiple_files=True,
        key="sidebar_clinical_upload",
    )

    if uploaded_files:
        for uploaded_file in uploaded_files:
            uploaded_reports.append({
                "filename": uploaded_file.name,
                "file_type": uploaded_file.type,
                "file_size": uploaded_file.size,
            })
        st.success(f"{len(uploaded_files)} document(s) added.")
        for uploaded_file in uploaded_files:
            st.caption(f"Document: {uploaded_file.name}")

    st.divider()
    st.markdown("### Clinical Notes")
    clinical_notes = st.text_area(
        "Patient observations",
        placeholder="Symptoms, clinical observations, previous diagnoses...",
        height=100,
        key="sidebar_clinical_notes",
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("### Medication Information")
    medications = st.text_area(
        "Current medications",
        placeholder="Enter current medicines...",
        height=75,
        key="sidebar_current_medications",
    )
    recent_medication = st.text_area(
        "Previous medications",
        placeholder="Enter previously used medicines...",
        height=75,
        key="sidebar_previous_medications",
    )
    st.caption(
        "Medication information is collected for clinical review. "
        "This prototype does not independently confirm drug interactions."
    )


# ============================================================
# HEADER AND NAVIGATION
# ============================================================

st.html("""
<div style="
    background: linear-gradient(120deg, #123B65, #2476A8);
    padding: 32px 36px;
    border-radius: 16px;
    margin-bottom: 24px;
    box-shadow: 0 4px 14px rgba(20, 60, 100, 0.12);
">
    <h1 style="color:white;font-size:36px;margin:0;font-weight:750;">
        T2D-EviGuide
    </h1>
    <p style="color:#EAF5FC;font-size:19px;margin:10px 0;">
        Early Risk Assessment of Type 2 Diabetes
    </p>
    <p style="color:#D5E8F5;font-size:14px;margin-bottom:0;">
        Evidence-grounded clinical decision support using multimodal
        patient data, AI and medical literature.
    </p>
</div>
""")

(
    tab_overview,
    tab_screening,
    tab_assessment,
    tab_evidence,
    tab_safety,
    tab_medication,
) = st.tabs([
    "Patient Overview",
    "Diabetes Screening",
    "Clinical Assessment",
    "AI & Evidence",
    "Safety Review",
    "Medication Review",
])

with tab_overview:

    st.subheader("Patient Clinical Information")
    st.caption(
        "Enter demographic, anthropometric, laboratory, lifestyle, "
        "dietary and medical history information."
    )
    st.warning(
        "Demonstration note: The form contains prefilled sample values. "
        "Replace them with actual patient information before generating "
        "an assessment. Do not interpret default values as patient data."
    )

    section_heading("1. Patient & Demographic Information")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        age = st.number_input("Age", 1, 120, 45, 1)
    with col2:
        sex = st.selectbox(
            "Sex", ["Female", "Male", "Other", "Prefer not to say"]
        )
    with col3:
        marital_status = st.selectbox(
            "Marital Status",
            ["Single", "Married", "Divorced", "Widowed", "Separated",
             "Prefer not to say"],
        )
    with col4:
        residence = st.selectbox(
            "Residence", ["Urban", "Rural", "Semi-urban"]
        )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        occupation = st.text_input(
            "Occupation", placeholder="e.g. Student, Teacher"
        )
    with col2:
        work_type = st.selectbox(
            "Nature of Work",
            ["Mostly sedentary", "Mixed activity", "Physically active",
             "Heavy physical work", "Not applicable"],
        )
    with col3:
        family_history = st.selectbox(
            "Family History of Diabetes", ["Yes", "No", "Unknown"]
        )
    with col4:
        family_history_cvd = st.selectbox(
            "Family History of Cardiovascular Disease",
            ["Yes", "No", "Unknown"],
        )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        previous_prediabetes = st.selectbox(
            "Previous Prediabetes", ["Yes", "No", "Unknown"]
        )
    with col2:
        gestational_diabetes = st.selectbox(
            "History of Gestational Diabetes",
            ["Yes", "No", "Not applicable", "Unknown"],
        )
    with col3:
        pcos_history = st.selectbox(
            "PCOS History", ["Yes", "No", "Unknown", "Not applicable"]
        )
    with col4:
        residence_extra = st.selectbox(
            "Healthcare Access", ["Good", "Moderate", "Limited", "Unknown"]
        )

    previous_high_glucose = st.selectbox(
        "Have you ever been found to have high blood glucose?",
        ["Yes", "No", "Unknown"],
        key="findrisc_high_glucose",
    )
    st.caption(
        "For example, elevated blood glucose during a health check-up, "
        "pregnancy or previous medical assessment."
    )

    findrisc_family_history = st.selectbox(
        "Does anyone in your family have diabetes?",
        [
            "No",
            "Yes - second-degree relative (grandparent, aunt or uncle)",
            "Yes - first-degree relative (parent, sibling or child)",
            "Unknown",
        ],
        key="findrisc_family_history",
    )

    section_heading("2. Anthropometric Measurements")
    col1, col2, col3 = st.columns(3)
    with col1:
        weight = st.number_input(
            "Weight (kg)", 1.0, 300.0, 60.0, 0.1
        )
    with col2:
        height = st.number_input(
            "Height (cm)", 50.0, 250.0, 157.5, 0.1
        )
    with col3:
        waist_circumference = st.number_input(
            "Waist Circumference (cm)", 30.0, 250.0, 80.0, 0.1
        )
        
    calculated_bmi = round(weight / ((height / 100) ** 2), 2)
    st.metric("Calculated BMI", f"{calculated_bmi:.1f} kg/m²")

    section_heading("3. Laboratory Measurements")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        fasting_glucose = st.number_input(
            "Fasting Blood Glucose (mg/dL)", 0.0, 600.0, 100.0, 0.1
        )
    with col2:
        hba1c = st.number_input("HbA1c (%)", 0.0, 20.0, 5.7, 0.1)
    with col3:
        total_cholesterol = st.number_input(
            "Total Cholesterol (mg/dL)", 0.0, 1000.0, 180.0, 0.1
        )
    with col4:
        hdl = st.number_input("HDL (mg/dL)", 0.0, 500.0, 50.0, 0.1)

    col1, col2 = st.columns(2)
    with col1:
        ldl = st.number_input("LDL (mg/dL)", 0.0, 1000.0, 100.0, 0.1)
    with col2:
        triglycerides = st.number_input(
            "Triglycerides (mg/dL)", 0.0, 2000.0, 130.0, 0.1
        )

    section_heading("4. Vital Signs")
    col1, col2 = st.columns(2)
    with col1:
        systolic_bp = st.number_input(
            "Systolic Blood Pressure (mmHg)", 50.0, 300.0, 120.0, 1.0
        )
    with col2:
        diastolic_bp = st.number_input(
            "Diastolic Blood Pressure (mmHg)", 30.0, 200.0, 80.0, 1.0
        )

    section_heading("5. Lifestyle & Physical Activity")
    col1, col2, col3 = st.columns(3)
    with col1:
        physical_activity = st.selectbox(
            "Physical Activity Frequency",
            ["Daily", "4–6 days/week", "2–3 days/week",
             "Less than once/week", "Never", "Unknown"],
        )
    with col2:
        activity_duration = st.number_input(
            "Exercise Duration (minutes/session)", 0.0, 600.0, 30.0, 5.0
        )
    with col3:
        sedentary_hours = st.number_input(
            "Sedentary Time (hours/day)", 0.0, 24.0, 6.0, 0.5
        )

    col1, col2, col3 = st.columns(3)
    with col1:
        sleep_duration = st.number_input(
            "Sleep Duration (hours/day)", 0.0, 24.0, 7.0, 0.5
        )
    with col2:
        smoking = st.selectbox(
            "Smoking Status",
            ["Never", "Former smoker", "Current smoker", "Unknown"],
        )

    with col3:
        alcohol = st.selectbox(
            "Alcohol Consumption",
            ["Never", "Occasional", "Regular", "Unknown"],
        )

    activity_30min = st.selectbox(
        "Do you engage in at least 30 minutes of physical activity daily?",
        ["Yes", "No", "Unknown"],
        key="findrisc_activity",
    )

    st.caption("Includes physical activity during work and leisure time.")

    section_heading("6. Dietary & Food Information")
    col1, col2, col3 = st.columns(3)
    with col1:
        fruit_vegetable_intake = st.selectbox(
            "Fruit & Vegetable Intake",
            ["=5 servings/day", "3–4 servings/day", "1–2 servings/day",
             "Rarely", "Unknown"],
        )
    with col2:
        whole_grain_intake = st.selectbox(
            "Whole Grain Intake",
            ["Daily", "Several times/week", "Occasionally",
             "Rarely", "Never", "Unknown"],
        )
    with col3:
        sugary_drinks = st.selectbox(
            "Sugary Beverage Consumption",
            ["None", "Less than once/week", "1–3 times/week",
             "4–6 times/week", "Daily", "Multiple times/day"],
        )

    col1, col2, col3 = st.columns(3)
    with col1:
        sweets_added_sugar = st.selectbox(
            "Sweets / Added Sugar",
            ["None", "Rarely", "1–3 times/week", "4–6 times/week", "Daily"],
        )
    with col2:
        fried_food = st.selectbox(
            "Fried / High-Fat Food",
            ["None", "Rarely", "1–3 times/week", "4–6 times/week", "Daily"],
        )
    with col3:
        processed_food = st.selectbox(
            "Processed / Packaged Food",
            ["None", "Rarely", "1–3 times/week", "4–6 times/week", "Daily"],
        )

    dietary_notes = st.text_area(
        "Additional Dietary Notes",
        placeholder="Meal pattern, special diet, food restrictions...",
        height=75,
    )
    section_heading("7. Medical History")
    blood_pressure_medication = st.selectbox(
        "Do you regularly take medication for high blood pressure?",
        ["Yes", "No", "Unknown"],
        key="findrisc_bp_medication",
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        hypertension = st.selectbox(
            "Hypertension", ["Diagnosed", "Not diagnosed", "Unknown"]
        )
    with col2:
        dyslipidemia = st.selectbox(
            "Dyslipidemia", ["Diagnosed", "Not diagnosed", "Unknown"]
        )
    with col3:
        cardiovascular_disease = st.selectbox(
            "Cardiovascular Disease", ["Yes", "No", "Unknown"]
        )

    col1, col2, col3 = st.columns(3)
    with col1:
        kidney_disease = st.selectbox(
            "Kidney Disease", ["Yes", "No", "Unknown"]
        )
    with col2:
        liver_disease = st.selectbox(
            "Liver Disease", ["Yes", "No", "Unknown"]
        )
    with col3:
        other_conditions = st.selectbox(
            "Other Chronic Conditions", ["Yes", "No", "Unknown"]
        )

    medical_history = st.text_area(
        "Additional Medical History",
        placeholder="Other relevant medical conditions or diagnoses...",
        height=75,
    )
    # ============================================================
# PATIENT DATA OBJECT
# ============================================================

patient_data = {
    "age": age,
    "sex": sex,
    "marital_status": marital_status,
    "occupation": occupation,
    "residence": residence,
    "work_type": work_type,
    "clinical_notes": clinical_notes,
    "healthcare_access": residence_extra,
    "family_history": family_history,
    "family_history_cvd": family_history_cvd,
    "previous_prediabetes": previous_prediabetes,
    "gestational_diabetes": gestational_diabetes,
    "pcos_history": pcos_history,
    "weight": weight,
    "height": height,
    "bmi": calculated_bmi,
    "waist_circumference": waist_circumference,
    "fasting_glucose": fasting_glucose,
    "hba1c": hba1c,
    "total_cholesterol": total_cholesterol,
    "hdl": hdl,
    "ldl": ldl,
    "triglycerides": triglycerides,
    "systolic_bp": systolic_bp,
    "diastolic_bp": diastolic_bp,
    "physical_activity": physical_activity,
    "activity_duration": activity_duration,
    "sedentary_hours": sedentary_hours,
    "sleep_duration": sleep_duration,
    "smoking": smoking,
    "alcohol": alcohol,
     "fruit_vegetable_intake": fruit_vegetable_intake,
    "whole_grain_intake": whole_grain_intake,
    "sugary_drinks": sugary_drinks,
    "sweets_added_sugar": sweets_added_sugar,
    "fried_food": fried_food,
    "processed_food": processed_food,
    "dietary_notes": dietary_notes,
    "hypertension": hypertension,
    "dyslipidemia": dyslipidemia,
    "cardiovascular_disease": cardiovascular_disease,
    "kidney_disease": kidney_disease,
    "liver_disease": liver_disease,
    "other_conditions": other_conditions,
    "medical_history": medical_history,
    "medications": medications,
    "recent_medication": recent_medication,
    "uploaded_reports": uploaded_reports,
}


# ============================================================
# FINDRISC CALCULATOR
# ============================================================

findrisc_scores = {}

# Age
if age < 45:
    findrisc_scores["Age"] = 0
elif age < 55:
    findrisc_scores["Age"] = 2
elif age < 65:
    findrisc_scores["Age"] = 3
else:
    findrisc_scores["Age"] = 4

# BMI
if calculated_bmi < 25:
    findrisc_scores["BMI"] = 0
elif calculated_bmi <= 30:
    findrisc_scores["BMI"] = 1
else:
    findrisc_scores["BMI"] = 3

# Waist circumference: sex-specific FINDRISC bands
if sex == "Female":
    if waist_circumference < 80:
        findrisc_scores["Waist circumference"] = 0
    elif waist_circumference <= 88:
        findrisc_scores["Waist circumference"] = 3
    else:
        findrisc_scores["Waist circumference"] = 4
elif sex == "Male":
    if waist_circumference < 94:
        findrisc_scores["Waist circumference"] = 0
    elif waist_circumference <= 102:
        findrisc_scores["Waist circumference"] = 3
    else:
        findrisc_scores["Waist circumference"] = 4

# Physical activity
if activity_30min == "Yes":
    findrisc_scores["Physical activity"] = 0
elif activity_30min == "No":
    findrisc_scores["Physical activity"] = 2

# Fruit and vegetable intake
if fruit_vegetable_intake == "Rarely":
    findrisc_scores["Fruit and vegetable intake"] = 1
elif fruit_vegetable_intake != "Unknown":
    findrisc_scores["Fruit and vegetable intake"] = 0

# Blood pressure medication
if blood_pressure_medication == "Yes":
    findrisc_scores["Blood pressure medication"] = 2
elif blood_pressure_medication == "No":
    findrisc_scores["Blood pressure medication"] = 0

# Previous high blood glucose
if previous_high_glucose == "Yes":
    findrisc_scores["Previous high blood glucose"] = 5
elif previous_high_glucose == "No":
    findrisc_scores["Previous high blood glucose"] = 0
# Family history
if findrisc_family_history.startswith("Yes - second-degree"):
    findrisc_scores["Family history"] = 3
elif findrisc_family_history.startswith("Yes - first-degree"):
    findrisc_scores["Family history"] = 5
elif findrisc_family_history == "No":
    findrisc_scores["Family history"] = 0

findrisc_complete = (
    len(findrisc_scores) == 8 and sex in ["Female", "Male"]
)
findrisc_total = sum(findrisc_scores.values()) if findrisc_complete else None

if findrisc_complete:
    if findrisc_total <= 6:
        findrisc_category = "Low Risk"
        findrisc_probability = "Approximately 1 in 100"
    elif findrisc_total <= 11:
        findrisc_category = "Slightly Elevated Risk"
        findrisc_probability = "Approximately 1 in 25"
    elif findrisc_total <= 14:
        findrisc_category = "Moderate Risk"
        findrisc_probability = "Approximately 1 in 6"
    elif findrisc_total <= 20:
        findrisc_category = "High Risk"
        findrisc_probability = "Approximately 1 in 3"
    else:
        findrisc_category = "Very High Risk"
        findrisc_probability = "Approximately 1 in 2"

# ============================================================
# 8–9. CLINICAL DATA SUMMARY AND OVERVIEW
# ============================================================

with tab_overview:
    section_heading("8. Clinical Data Summary")
    summary_rows = [
        {"Clinical Parameter": "Age", "Patient Information": f"{age} years"},
        {"Clinical Parameter": "Sex", "Patient Information": sex},
        {"Clinical Parameter": "BMI", "Patient Information": f"{calculated_bmi:.1f} kg/m²"},
        {"Clinical Parameter": "Fasting glucose", "Patient Information": f"{fasting_glucose:.1f} mg/dL"},
        {"Clinical Parameter": "HbA1c", "Patient Information": f"{hba1c:.1f}%"},
        {"Clinical Parameter": "Blood pressure", "Patient Information": f"{systolic_bp:.0f}/{diastolic_bp:.0f} mmHg"},
        {"Clinical Parameter": "Family history", "Patient Information": family_history},
        {"Clinical Parameter": "Healthcare access", "Patient Information": residence_extra},
        {"Clinical Parameter": "Physical activity", "Patient Information": physical_activity},
        {"Clinical Parameter": "Fruit & vegetables", "Patient Information": fruit_vegetable_intake},
        {"Clinical Parameter": "Whole grains", "Patient Information": whole_grain_intake},
        {"Clinical Parameter": "Sugary drinks", "Patient Information": sugary_drinks},
        {"Clinical Parameter": "Processed foods", "Patient Information": processed_food},
        {"Clinical Parameter": "Smoking", "Patient Information": smoking},
        {"Clinical Parameter": "Alcohol", "Patient Information": alcohol},
    ]
    st.dataframe(summary_rows, use_container_width=True, hide_index=True)

    section_heading("9. Visual Clinical Indicator Overview")
    st.caption(
        "Patient measurements compared with commonly used clinical reference "
        "thresholds. These are not an individualized diabetes prediction score."
    )
    fig, axes = plt.subplots(1, 3, figsize=(14, 3.8))
    indicators = [
        ("BMI", calculated_bmi, 23, 25, "kg/m²", 40),
        ("Fasting Glucose", fasting_glucose, 100, 126, "mg/dL", 250),
        ("HbA1c", hba1c, 5.7, 6.5, "%", 12),
    ]
    for ax, (name, value, lower, upper, unit, maximum) in zip(axes, indicators):
        ax.barh([name], [value])
        ax.axvline(lower, linestyle="--", label=f"First threshold: {lower}")
        ax.axvline(upper, linestyle=":", label=f"Second threshold: {upper}")
        ax.set_xlim(0, maximum)
        ax.set_title(f"{name}: {value:.1f} {unit}")
        ax.set_xlabel("Measured value")
        ax.legend(fontsize=7)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


# ============================================================
# DIABETES SCREENING TAB
# ============================================================

with tab_screening:
    section_heading("Diabetes Risk Screening – FINDRISC")
    st.info(
        "FINDRISC estimates future Type 2 Diabetes risk using eight risk factors. "
        "It is a screening instrument and does not diagnose diabetes."
    )
    if findrisc_complete:
        col1, col2, col3 = st.columns(3)
        col1.metric("FINDRISC Score", f"{findrisc_total} / 26")
        col2.metric("Risk Category", findrisc_category)
        col3.metric("Original 10-year Risk Estimate", findrisc_probability)
        st.progress(findrisc_total / 26)
        st.subheader("Risk Factor Breakdown")
        for factor, score in findrisc_scores.items():
            st.write(f"**{factor}:** {score} points")
        fig, ax = plt.subplots(figsize=(9, 4.5))
        factors = list(findrisc_scores.keys())
        scores = list(findrisc_scores.values())
        bars = ax.barh(factors, scores)
        ax.set_xlabel("Points contributed")
        ax.set_title("Individual FINDRISC Risk Factor Contributions")
        ax.set_xlim(0, max(max(scores, default=0) + 1, 6))
        ax.invert_yaxis()
        for bar, score in zip(bars, scores):
            ax.text(score + 0.05, bar.get_y() + bar.get_height() / 2, str(score), va="center")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption(
            "The probability estimates originate from the Finnish FINDRISC population. "
            "They are not India-specific predictions or individualized probabilities."
        )
        st.warning(
            "FINDRISC is not a diagnostic test. Clinical assessment and laboratory "
            "testing are needed to evaluate diabetes."
        )
    else:
        st.warning(
            "Complete all eight FINDRISC inputs. Unknown or missing responses are "
            "not automatically scored as zero. Sex-specific waist information is required."
        )


# ============================================================
# CLINICAL DATA VALIDATION AND ASSESSMENT GENERATION
# ============================================================

try:
    validation_result = validate_patient_data(patient_data)
except Exception as validation_error:
    validation_result = {
        "is_valid": False,
        "errors": [f"Validation could not be completed: {validation_error}"],
        "warnings": [],
    }

with tab_assessment:
    section_heading("Clinical Data Validation")
    if validation_result.get("is_valid", False):
        st.success("Patient data validation completed successfully.")
    else:
        st.error("Please review the following clinical data issues:")
        for error in validation_result.get("errors", []):
            st.error(str(error))

    if validation_result.get("warnings"):
        st.warning("Validation Warnings")
        for warning in validation_result.get("warnings", []):
            st.write(f"• {warning}")

    validated_bmi = validation_result.get("calculated_bmi")
    if validated_bmi is not None:
        st.metric("Validated BMI", f"{validated_bmi:.1f} kg/m²")

    st.divider()
    section_heading("AI-Assisted Evidence-Grounded Clinical Assessment")
    st.caption(
        "The system retrieves medical literature and uses an LLM to prepare a "
        "structured interpretation. The output is a research prototype result "
        "and requires qualified clinical review."
    )

    if st.button("Generate Clinical Assessment", type="primary", use_container_width=True):
        if not validation_result.get("is_valid", False):
            st.error("Assessment was not generated because patient data validation did not pass.")
            st.session_state.pop("assessment_pdf_data", None)
        else:
            with st.spinner("Validating information, retrieving medical evidence and generating the assessment..."):
                try:
                    result = generate_risk_assessment(patient_data)
                    if not isinstance(result, dict):
                        raise TypeError("The assessment module returned an unexpected result format.")

                    if result.get("success"):
                        assessment_text = result.get("assessment", "")
                        raw_evidence = result.get("evidence", [])
                        if isinstance(raw_evidence, dict):
                            raw_evidence = raw_evidence.get("evidence", raw_evidence.get("documents", []))
                        if not isinstance(raw_evidence, list):
                            raw_evidence = []

                        numbered_evidence = []
                        for index, item in enumerate(raw_evidence, start=1):
                            if isinstance(item, dict):
                                entry = dict(item)
                                entry["evidence_number"] = entry.get("evidence_number") or index
                                numbered_evidence.append(entry)

                        try:
                            verification = verify_assessment(assessment_text, numbered_evidence)
                            if not isinstance(verification, dict):
                                verification = {"status": "UNKNOWN", "message": "Verifier returned an unexpected format."}
                        except Exception as verify_error:
                            verification = {
                                "status": "REVIEW REQUIRED",
                                "message": f"Evidence verification could not be completed: {verify_error}",
                                "total_references_found": 0,
                                "total_verified": 0,
                                "total_unverified": 0,
                            }

                        st.session_state["assessment_pdf_data"] = {
                            "assessment_text": assessment_text,
                            "patient_summary": result.get("patient_summary", ""),
                            "evidence": numbered_evidence,
                            "guardrail_status": result.get("guardrail_status", "NOT AVAILABLE"),
                            "guardrail_flags": result.get("guardrail_flags", {}),
                            "verification": verification,
                            "clinical_question": result.get("clinical_question", ""),
                        }
                        st.success("Clinical assessment generated successfully.")
                    else:
                        st.session_state.pop("assessment_pdf_data", None)
                        st.error("The assessment could not be generated.")
                        st.warning(result.get("assessment", "Check evidence retrieval, API configuration and the application terminal."))
                except Exception as assessment_error:
                    st.session_state.pop("assessment_pdf_data", None)
                    st.error("An unexpected error occurred while generating the assessment.")
                    st.exception(assessment_error)

    report_data = st.session_state.get("assessment_pdf_data")
    if report_data:
        st.divider()
        section_heading("Generated Clinical Assessment")
        st.markdown(report_data.get("assessment_text", "Assessment text is unavailable."))

        guardrail_status = report_data.get("guardrail_status", "NOT AVAILABLE")
        if guardrail_status == "NO FLAGS DETECTED":
            st.success("Safety checks completed: no heuristic safety flags detected.")
        elif guardrail_status == "REVIEW REQUIRED":
            st.warning("Some generated content requires additional safety review.")
        else:
            st.info(f"Safety check status: {guardrail_status}")

        verification = report_data.get("verification", {})
        status = verification.get("status", "UNKNOWN")
        col1, col2, col3 = st.columns(3)
        col1.metric("References Found", verification.get("total_references_found", verification.get("evidence_references_found", 0)))
        col2.metric("Verified", verification.get("total_verified", verification.get("verified_references", 0)))
        col3.metric("Needs Review", verification.get("total_unverified", verification.get("unverified_references", 0)))
        if status == "VERIFIED":
            st.success("Explicit evidence identifiers matched retrieved evidence items.")
        elif status == "REVIEW REQUIRED":
            st.warning("Evidence verification requires manual review.")
        else:
            st.info("Evidence verification status is not confirmed.")
        st.info(verification.get("message", "Evidence verification completed."))

        try:
            report_pdf = generate_assessment_pdf(
                assessment_text=report_data["assessment_text"],
                patient_summary=report_data["patient_summary"],
                evidence=report_data["evidence"],
                guardrail_status=report_data["guardrail_status"],
                verification=report_data["verification"],
            )
            st.download_button(
                label="Download Assessment Report (PDF)",
                data=report_pdf,
                file_name="T2D_EviGuide_Assessment_Report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as pdf_error:
            st.error("The PDF report could not be generated.")
            st.exception(pdf_error)
    else:
        st.info("Complete the patient information and select Generate Clinical Assessment to view the AI-supported report.")


# ============================================================
# AI & EVIDENCE TAB
# ============================================================

with tab_evidence:
    section_heading("Supporting Medical Evidence")
    report_data = st.session_state.get("assessment_pdf_data")
    if not report_data:
        st.info("Generate an assessment from the Clinical Assessment tab. Retrieved articles and verification details will appear here.")
    else:
        evidence_items = report_data.get("evidence", [])
        verification = report_data.get("verification", {})
        st.caption("Review the retrieved medical literature and source details. Retrieval does not establish that an article supports every generated claim.")
        if evidence_items:
            evidence_table = []
            for item in evidence_items:
                evidence_table.append({
                    "Evidence": item.get("evidence_number", ""),
                    "Article Title": item.get("title", "Title unavailable"),
                    "Article ID": item.get("article_id", ""),
                    "Source": item.get("source", ""),
                    "Year": item.get("year", item.get("publication_year", "")),
                    "PMID": item.get("pmid", ""),
                })
            st.success(f"{len(evidence_items)} evidence item(s) retrieved.")
            st.dataframe(evidence_table, use_container_width=True, hide_index=True)
            for item in evidence_items:
                evidence_number = item.get("evidence_number", "")
                article_id = item.get("article_id", "Unknown")
                title = item.get("title") or item.get("source") or article_id
                with st.expander(f"Evidence {evidence_number} – {title}"):
                    st.write(item.get("title", "No title available."))
                    evidence_text = item.get("text", item.get("document", "No evidence text available."))
                    st.write(evidence_text)
                    publication_year = item.get("year", item.get("publication_year", ""))
                    if publication_year:
                        st.caption(f"Publication year: {publication_year}")
                    if item.get("source"):
                        st.caption(f"Source: {item['source']}")
                    if item.get("pmid"):
                        st.caption(f"PMID: {item['pmid']}")
                    if item.get("doi"):
                        st.caption(f"DOI: {item['doi']}")
        else:
            st.warning("No supporting medical evidence was retrieved for the latest assessment.")

        st.markdown("### Evidence Verification")
        status = verification.get("status", "UNKNOWN")
        col1, col2, col3 = st.columns(3)
        col1.metric("References Found", verification.get("total_references_found", verification.get("evidence_references_found", 0)))
        col2.metric("Verified", verification.get("total_verified", verification.get("verified_references", 0)))
        col3.metric("Needs Review", verification.get("total_unverified", verification.get("unverified_references", 0)))
        if status == "VERIFIED":
            st.success("Explicit evidence identifiers matched retrieved evidence items.")
        elif status == "REVIEW REQUIRED":
            st.warning("Evidence verification requires manual review.")
        else:
            st.info("Evidence verification could not confirm all references.")
        st.info(verification.get("message", "Evidence verification completed."))
        st.caption("Reference matching does not prove clinical accuracy or confirm that every source supports every claim.")


# ============================================================
# SAFETY REVIEW TAB
# ============================================================

with tab_safety:
    section_heading("Clinical Safety Review")
    st.info("This section explains the safety boundaries of the T2D-EviGuide research prototype.")
    st.markdown(
        "- The application does not provide an autonomous diagnosis.\n"
        "- AI-generated interpretations require qualified clinician review.\n"
        "- Laboratory findings require appropriate clinical interpretation and confirmation where indicated.\n"
        "- Evidence identifier matching does not establish clinical accuracy.\n"
        "- The application does not prescribe or recommend medication changes.\n"
        "- Uploaded report names and metadata are recorded in this prototype; this dashboard code does not extract report contents."
    )
    report_data = st.session_state.get("assessment_pdf_data")
    if report_data:
        st.markdown("### Assessment Safety Status")
        status = report_data.get("guardrail_status", "NOT AVAILABLE")
        if status == "NO FLAGS DETECTED":
            st.success("No heuristic safety flags were detected by the configured checks.")
        elif status == "REVIEW REQUIRED":
            st.warning("The configured safety checks flagged content for review.")
        else:
            st.info(f"Safety status: {status}")
        flags = report_data.get("guardrail_flags", {})
        if flags:
            with st.expander("Safety Check Details"):
                if isinstance(flags, dict):
                    st.json(flags)
                else:
                    st.write(flags)
    st.caption("This prototype is not clinically validated and is intended for academic research and evidence-support demonstration.")


# ============================================================
# MEDICATION REVIEW TAB
# ============================================================

with tab_medication:
    section_heading("Medication Information Review")
    medication_rows = []
    for line in medications.splitlines():
        for med in line.split(","):
            med = med.strip()
            if med:
                medication_rows.append({"Medication": med, "Review Status": "Current medication"})
    for line in recent_medication.splitlines():
        for med in line.split(","):
            med = med.strip()
            if med:
                medication_rows.append({"Medication": med, "Review Status": "Previous medication"})

    unique_medications = []
    seen_medications = set()
    for item in medication_rows:
        key = (item["Medication"].casefold(), item["Review Status"])
        if key not in seen_medications:
            seen_medications.add(key)
            unique_medications.append(item)

    if unique_medications:
        st.dataframe(unique_medications, use_container_width=True, hide_index=True)
        st.info("Medication information is displayed for clinical review. A verified interaction assessment requires dedicated drug-interaction evidence and patient-specific review.")
    else:
        st.info("No medication information was entered in the sidebar.")
    st.caption("This research prototype does not confirm drug interactions, recommend medication changes or provide prescribing instructions.")


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div style="text-align:center;color:#60758A;padding:24px 8px 8px 8px;">
        <strong>T2D-EviGuide</strong><br>
        MSc Healthcare Informatics and Data Analytics<br><br>
        Experimental evidence-support research prototype.<br>
        Not clinically validated. Does not provide autonomous diagnosis or medication prescribing.
    </div>
    """,
    unsafe_allow_html=True,
)
