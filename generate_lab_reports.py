"""
Synthetic Medical Lab Report PDF Generator
Generates 100+ realistic Indian hospital-style lab reports (CBC, LFT, KFT, Lipid Profile, Thyroid, Urine).
"""

import os
import random
import string
from datetime import datetime, timedelta
from faker import Faker
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor, black, white, gray
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
)
from reportlab.pdfgen import canvas

fake = Faker("en_IN")

# ── Hospital Templates ──────────────────────────────────────────────────────

HOSPITALS = [
    {
        "name": "MEDANTA - THE MEDICITY",
        "address": "CH Baktawar Singh Rd, Sector 38, Gurugram, Haryana 122001",
        "phone": "0124-4141414",
        "email": "info@medanta.org",
        "accent": "#1a5276",
        "department": "Department of Laboratory Medicine",
    },
    {
        "name": "APOLLO HOSPITALS",
        "address": "Jubilee Hills, Hyderabad, Telangana 500033",
        "phone": "040-23607777",
        "email": "info@apollohospitals.com",
        "accent": "#0b5394",
        "department": "Department of Clinical Pathology",
    },
    {
        "name": "FORTIS MEMORIAL RESEARCH INSTITUTE",
        "address": "Sector 44, Gurugram, Haryana 122002",
        "phone": "0124-4962200",
        "email": "info@fortishealthcare.com",
        "accent": "#274e13",
        "department": "Department of Laboratory Sciences",
    },
    {
        "name": "MAX SUPER SPECIALITY HOSPITAL",
        "address": "1, 2, Press Enclave Road, Saket, New Delhi 110017",
        "phone": "011-26515050",
        "email": "info@maxhealthcare.com",
        "accent": "#7b241c",
        "department": "Department of Pathology & Lab Medicine",
    },
    {
        "name": "SRL DIAGNOSTICS",
        "address": "Prime Square, Plot No. 1, S.V. Road, Goregaon (W), Mumbai 400062",
        "phone": "022-71179999",
        "email": "info@srldiagnostics.com",
        "accent": "#1f618d",
        "department": "Clinical Reference Laboratory",
    },
    {
        "name": "DR. LAL PATHLABS",
        "address": "Block E, Sector 18, Rohini, New Delhi 110085",
        "phone": "011-39885050",
        "email": "info@lalpathlabs.com",
        "accent": "#6c3483",
        "department": "Department of Clinical Biochemistry",
    },
    {
        "name": "NARAYANA HEALTH",
        "address": "258/A, Bommasandra Industrial Area, Bangalore 560099",
        "phone": "080-71222222",
        "email": "info@narayanahealth.org",
        "accent": "#117864",
        "department": "Department of Laboratory Medicine",
    },
    {
        "name": "MANIPAL HOSPITALS",
        "address": "98, HAL Old Airport Rd, Kodihalli, Bangalore 560017",
        "phone": "080-25024444",
        "email": "info@manipalhospitals.com",
        "accent": "#1e8449",
        "department": "Department of Diagnostic Services",
    },
]

# ── Test Panels with Reference Ranges ────────────────────────────────────────

TEST_PANELS = {
    "CBC (Complete Blood Count)": {
        "sample_type": "BLOOD (EDTA)",
        "department_suffix": "HEMATOLOGY",
        "tests": [
            # (name, unit, ref_low, ref_high, mean, std, method)
            ("Hemoglobin", "gm/dL", 13.0, 17.0, 14.5, 1.5, "Spectrophotometry"),
            ("Hematocrit", "%", 40.0, 50.0, 44.0, 4.0, "Derived"),
            ("RBC Count", "Miln/Cumm", 4.5, 5.5, 4.9, 0.4, "Impedance variation"),
            ("MCV", "fL", 83.0, 101.0, 90.0, 6.0, "Derived"),
            ("MCH", "pg", 27.0, 32.0, 29.5, 2.0, "Derived"),
            ("MCHC", "g/dL", 31.5, 34.5, 33.0, 1.5, "Derived"),
            ("RDW", "%", 11.6, 14.0, 12.8, 1.0, "Derived"),
            ("Platelet Count", "10^3/uL", 150, 410, 250, 60, "Impedance variation"),
            ("MPV", "fL", 8.6, 15.5, 10.5, 2.0, "Derived"),
            ("WBC", "10^3/uL", 4.0, 10.0, 7.0, 2.0, "Impedance variation"),
            ("Neutrophil", "%", 40.0, 80.0, 58.0, 10.0, "Flow cytometry"),
            ("Lymphocyte", "%", 20.0, 40.0, 30.0, 6.0, "Flow cytometry"),
            ("Eosinophil", "%", 1.0, 6.0, 3.0, 1.5, "Flow cytometry"),
            ("Monocyte", "%", 2.0, 10.0, 5.0, 2.0, "Flow cytometry"),
            ("Basophil", "%", 0.0, 2.0, 0.5, 0.3, "Flow cytometry"),
            ("ESR", "mm/hr", 0, 15, 8, 5, "Westergren"),
        ],
    },
    "Liver Function Test (LFT)": {
        "sample_type": "BLOOD (SERUM)",
        "department_suffix": "BIOCHEMISTRY",
        "tests": [
            ("Total Bilirubin", "mg/dL", 0.1, 1.2, 0.7, 0.3, "Diazo method"),
            ("Direct Bilirubin", "mg/dL", 0.0, 0.3, 0.15, 0.1, "Diazo method"),
            ("Indirect Bilirubin", "mg/dL", 0.1, 0.9, 0.5, 0.2, "Calculated"),
            ("SGOT (AST)", "U/L", 5, 40, 25, 10, "UV Kinetic (IFCC)"),
            ("SGPT (ALT)", "U/L", 7, 56, 30, 15, "UV Kinetic (IFCC)"),
            ("Alkaline Phosphatase", "U/L", 44, 147, 90, 30, "PNPP method"),
            ("Total Protein", "g/dL", 6.0, 8.3, 7.0, 0.5, "Biuret method"),
            ("Albumin", "g/dL", 3.5, 5.5, 4.2, 0.4, "BCG method"),
            ("Globulin", "g/dL", 2.0, 3.5, 2.8, 0.4, "Calculated"),
            ("A/G Ratio", "", 1.0, 2.0, 1.5, 0.3, "Calculated"),
            ("GGT", "U/L", 0, 55, 28, 15, "Enzymatic"),
        ],
    },
    "Kidney Function Test (KFT)": {
        "sample_type": "BLOOD (SERUM)",
        "department_suffix": "BIOCHEMISTRY",
        "tests": [
            ("Blood Urea", "mg/dL", 17, 43, 30, 8, "Urease-GLDH"),
            ("Blood Urea Nitrogen (BUN)", "mg/dL", 8, 20, 14, 4, "Calculated"),
            ("Serum Creatinine", "mg/dL", 0.7, 1.3, 1.0, 0.2, "Jaffe's method"),
            ("Uric Acid", "mg/dL", 3.5, 7.2, 5.5, 1.2, "Uricase method"),
            ("Sodium", "mEq/L", 136, 146, 140, 3, "Ion Selective Electrode"),
            ("Potassium", "mEq/L", 3.5, 5.1, 4.3, 0.4, "Ion Selective Electrode"),
            ("Chloride", "mEq/L", 98, 106, 102, 3, "Ion Selective Electrode"),
            ("Calcium", "mg/dL", 8.5, 10.5, 9.5, 0.6, "Arsenazo III"),
            ("Phosphorus", "mg/dL", 2.5, 4.5, 3.5, 0.6, "Molybdate UV"),
            ("eGFR", "mL/min/1.73m2", 90, 120, 105, 15, "CKD-EPI"),
        ],
    },
    "Lipid Profile": {
        "sample_type": "BLOOD (SERUM) - FASTING",
        "department_suffix": "BIOCHEMISTRY",
        "tests": [
            ("Total Cholesterol", "mg/dL", 0, 200, 190, 40, "CHOD-PAP"),
            ("Triglycerides", "mg/dL", 0, 150, 140, 50, "GPO-PAP"),
            ("HDL Cholesterol", "mg/dL", 40, 60, 48, 10, "Direct method"),
            ("LDL Cholesterol", "mg/dL", 0, 100, 110, 35, "Friedewald formula"),
            ("VLDL Cholesterol", "mg/dL", 5, 40, 25, 10, "Calculated"),
            ("Total Cholesterol/HDL Ratio", "", 0, 5.0, 4.0, 1.0, "Calculated"),
            ("LDL/HDL Ratio", "", 0, 3.5, 2.3, 0.8, "Calculated"),
            ("Non-HDL Cholesterol", "mg/dL", 0, 130, 140, 40, "Calculated"),
        ],
    },
    "Thyroid Function Test": {
        "sample_type": "BLOOD (SERUM)",
        "department_suffix": "IMMUNOLOGY",
        "tests": [
            ("TSH (Thyroid Stimulating Hormone)", "uIU/mL", 0.27, 4.2, 2.5, 1.5, "ECLIA"),
            ("Free T3 (Triiodothyronine)", "pg/mL", 2.0, 4.4, 3.1, 0.6, "ECLIA"),
            ("Free T4 (Thyroxine)", "ng/dL", 0.93, 1.7, 1.2, 0.3, "ECLIA"),
            ("Total T3", "ng/dL", 80, 200, 130, 30, "ECLIA"),
            ("Total T4", "ug/dL", 5.1, 14.1, 8.5, 2.5, "ECLIA"),
        ],
    },
    "Urine Routine Examination": {
        "sample_type": "URINE (MIDSTREAM)",
        "department_suffix": "CLINICAL PATHOLOGY",
        "tests": [
            ("Colour", "", None, None, None, None, "Visual"),
            ("Appearance", "", None, None, None, None, "Visual"),
            ("Specific Gravity", "", 1.005, 1.030, 1.018, 0.008, "Refractometer"),
            ("pH", "", 4.6, 8.0, 6.0, 0.8, "Dipstick"),
            ("Protein", "mg/dL", None, None, None, None, "Dipstick"),
            ("Glucose", "mg/dL", None, None, None, None, "Dipstick"),
            ("Ketone Bodies", "", None, None, None, None, "Dipstick"),
            ("Bilirubin", "", None, None, None, None, "Dipstick"),
            ("Urobilinogen", "mg/dL", 0.1, 1.0, 0.5, 0.2, "Dipstick"),
            ("RBC", "/HPF", 0, 5, 2, 2, "Microscopy"),
            ("WBC (Pus Cells)", "/HPF", 0, 5, 2, 2, "Microscopy"),
            ("Epithelial Cells", "/HPF", 0, 5, 2, 1, "Microscopy"),
            ("Casts", "/LPF", None, None, None, None, "Microscopy"),
            ("Crystals", "/HPF", None, None, None, None, "Microscopy"),
        ],
    },
    "HbA1c (Glycated Hemoglobin)": {
        "sample_type": "BLOOD (EDTA)",
        "department_suffix": "BIOCHEMISTRY",
        "tests": [
            ("HbA1c", "%", 4.0, 5.6, 5.5, 1.0, "HPLC"),
            ("Estimated Average Glucose (eAG)", "mg/dL", 68, 126, 111, 25, "Calculated"),
            ("Fasting Blood Sugar", "mg/dL", 70, 100, 95, 20, "GOD-POD"),
            ("Post Prandial Blood Sugar", "mg/dL", 70, 140, 120, 30, "GOD-POD"),
        ],
    },
    "Vitamin Panel": {
        "sample_type": "BLOOD (SERUM)",
        "department_suffix": "BIOCHEMISTRY",
        "tests": [
            ("Vitamin D (25-OH)", "ng/mL", 30, 100, 28, 15, "ECLIA"),
            ("Vitamin B12", "pg/mL", 211, 946, 400, 200, "ECLIA"),
            ("Folic Acid", "ng/mL", 3.9, 26.8, 12, 6, "ECLIA"),
            ("Iron", "ug/dL", 60, 170, 100, 35, "Ferrozine"),
            ("Ferritin", "ng/mL", 30, 400, 150, 80, "ECLIA"),
            ("TIBC", "ug/dL", 250, 370, 310, 40, "Colorimetric"),
            ("Transferrin Saturation", "%", 20, 50, 32, 10, "Calculated"),
        ],
    },
}

URINE_COLORS = ["Pale Yellow", "Light Yellow", "Yellow", "Dark Yellow", "Amber"]
URINE_APPEARANCE = ["Clear", "Slightly Turbid", "Turbid"]
URINE_QUALITATIVE = ["Nil", "Nil", "Nil", "Nil", "Trace", "1+"]

DOCTOR_NAMES = [
    "Dr. Rajesh Kumar", "Dr. Sunita Sharma", "Dr. Vikram Singh", "Dr. Priya Mehta",
    "Dr. Anil Gupta", "Dr. Kavita Reddy", "Dr. Suresh Patel", "Dr. Deepa Nair",
    "Dr. Manoj Tiwari", "Dr. Anita Deshmukh", "Dr. Ravi Shankar", "Dr. Pooja Verma",
    "Dr. Sanjay Joshi", "Dr. Meera Iyer", "Dr. Amit Kapoor", "Dr. Neha Saxena",
]


def generate_patient():
    gender = random.choice(["Male", "Female"])
    if gender == "Male":
        name = f"Mr. {fake.first_name_male()} {fake.last_name()}"
    else:
        name = f"Ms. {fake.first_name_female()} {fake.last_name()}"
    age = random.randint(18, 75)
    uhid = f"RL{random.randint(100000, 999999):06d}"
    visit_id = f"LDTY{random.randint(1000, 9999)}"
    collected = fake.date_time_between(start_date="-1y", end_date="now")
    received = collected + timedelta(minutes=random.randint(30, 180))
    reported = received + timedelta(minutes=random.randint(60, 300))
    return {
        "name": name,
        "gender": gender,
        "age": age,
        "uhid": uhid,
        "visit_id": visit_id,
        "collected": collected,
        "received": received,
        "reported": reported,
        "referred_by": random.choice(DOCTOR_NAMES + ["Dr. SELF"]),
    }


def generate_test_value(test_info):
    name, unit, ref_low, ref_high, mean, std, method = test_info

    # Handle qualitative tests (urine)
    if mean is None:
        if name == "Colour":
            return random.choice(URINE_COLORS), ""
        elif name == "Appearance":
            return random.choice(URINE_APPEARANCE), ""
        elif name in ("Protein", "Glucose", "Ketone Bodies", "Bilirubin"):
            return random.choice(URINE_QUALITATIVE), ""
        elif name in ("Casts", "Crystals"):
            return random.choice(["Nil", "Nil", "Nil", "Few"]), ""
        return "Normal", ""

    # Generate value with some abnormals (~15% chance)
    if random.random() < 0.15:
        # Generate abnormal value
        if random.random() < 0.5:
            value = ref_low - abs(random.gauss(0, std * 0.3))
        else:
            value = ref_high + abs(random.gauss(0, std * 0.3))
    else:
        value = random.gauss(mean, std * 0.5)

    # Determine flag
    if value < ref_low:
        flag = "Low"
    elif value > ref_high:
        flag = "High"
    else:
        flag = "Normal"

    # Round appropriately
    if ref_high and ref_high > 100:
        value = round(value, 0)
    elif ref_high and ref_high > 10:
        value = round(value, 1)
    else:
        value = round(value, 2)

    return value, flag


def build_pdf(patient, panel_name, panel_data, hospital, filepath):
    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        topMargin=1.2 * cm,
        bottomMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
    )

    accent = HexColor(hospital["accent"])
    elements = []

    # ── Styles ──
    styles = getSampleStyleSheet()
    style_hospital = ParagraphStyle(
        "Hospital", fontSize=14, fontName="Helvetica-Bold",
        textColor=accent, alignment=TA_CENTER, spaceAfter=2,
    )
    style_address = ParagraphStyle(
        "Address", fontSize=7, fontName="Helvetica",
        textColor=gray, alignment=TA_CENTER, spaceAfter=1,
    )
    style_dept = ParagraphStyle(
        "Dept", fontSize=9, fontName="Helvetica-Bold",
        textColor=white, alignment=TA_CENTER,
    )
    style_section = ParagraphStyle(
        "Section", fontSize=9, fontName="Helvetica-Bold",
        textColor=accent, spaceAfter=4,
    )
    style_normal = ParagraphStyle("Norm", fontSize=7.5, fontName="Helvetica")
    style_bold = ParagraphStyle("Bold7", fontSize=7.5, fontName="Helvetica-Bold")
    style_small = ParagraphStyle("Small", fontSize=6.5, fontName="Helvetica", textColor=gray)
    style_flag_high = ParagraphStyle("FlagH", fontSize=7.5, fontName="Helvetica-Bold", textColor=HexColor("#c0392b"))
    style_flag_low = ParagraphStyle("FlagL", fontSize=7.5, fontName="Helvetica-Bold", textColor=HexColor("#2471a3"))

    # ── Hospital Header ──
    elements.append(Paragraph(hospital["name"], style_hospital))
    elements.append(Paragraph(hospital["address"], style_address))
    elements.append(Paragraph(
        f"Phone: {hospital['phone']}  |  Email: {hospital['email']}", style_address
    ))
    elements.append(Spacer(1, 3 * mm))

    # ── Patient Info Table ──
    col_date = patient["collected"]
    patient_data = [
        [
            Paragraph(f"<b>Patient Name:</b> {patient['name']}", style_normal),
            Paragraph(f"<b>Collected:</b> {col_date.strftime('%d %b %Y %H:%M')}", style_normal),
        ],
        [
            Paragraph(f"<b>Gender:</b> {patient['gender']}", style_normal),
            Paragraph(f"<b>Received:</b> {patient['received'].strftime('%d %b %Y %H:%M')}", style_normal),
        ],
        [
            Paragraph(f"<b>Age:</b> {patient['age']} Y", style_normal),
            Paragraph(f"<b>Reported:</b> {patient['reported'].strftime('%d %b %Y %H:%M')}", style_normal),
        ],
        [
            Paragraph(f"<b>UHID:</b> {patient['uhid']}", style_normal),
            Paragraph(f"<b>Referred by:</b> {patient['referred_by']}", style_normal),
        ],
        [
            Paragraph(f"<b>Visit ID:</b> {patient['visit_id']}", style_normal),
            Paragraph("<b>Report Status:</b> Final Report", style_normal),
        ],
    ]
    pt = Table(patient_data, colWidths=[9 * cm, 9 * cm])
    pt.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ("BOX", (0, 0), (-1, -1), 0.5, accent),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, HexColor("#dddddd")),
        ("BACKGROUND", (0, 0), (-1, -1), HexColor("#f8f9fa")),
    ]))
    elements.append(pt)
    elements.append(Spacer(1, 3 * mm))

    # ── Department Banner ──
    dept_text = f"{hospital['department']} - {panel_data['department_suffix']}"
    dept_table = Table(
        [[Paragraph(dept_text, style_dept)]],
        colWidths=[18 * cm],
    )
    dept_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), accent),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(dept_table)
    elements.append(Spacer(1, 4 * mm))

    # ── Panel Title ──
    elements.append(Paragraph(
        f"<b>{panel_name}</b> , {panel_data['sample_type']}", style_section
    ))
    elements.append(Spacer(1, 2 * mm))

    # ── Results Table ──
    header = [
        Paragraph("<b>Test Name</b>", style_bold),
        Paragraph(f"<b>{col_date.strftime('%d %b %Y')}<br/>{col_date.strftime('%H:%M')}</b>", style_bold),
        Paragraph("<b>Your Value</b>", style_bold),
        Paragraph("<b>Units</b>", style_bold),
        Paragraph("<b>Biological Reference Interval</b>", style_bold),
    ]
    table_data = [header]

    for test in panel_data["tests"]:
        name, unit, ref_low, ref_high, mean, std, method = test
        value, flag = generate_test_value(test)

        # Pick flag style
        if flag == "High":
            flag_style = style_flag_high
        elif flag == "Low":
            flag_style = style_flag_low
        else:
            flag_style = style_normal

        # Reference range string
        if ref_low is not None and ref_high is not None:
            ref_str = f"{ref_low} - {ref_high}"
        else:
            ref_str = ""

        # Value display
        if isinstance(value, float):
            val_str = f"{value:g}"
        else:
            val_str = str(value)

        flag_str = flag if flag in ("High", "Low") else "Normal"
        if isinstance(value, str) and value in URINE_COLORS + URINE_APPEARANCE + URINE_QUALITATIVE + ["Nil", "Few", "Normal"]:
            flag_str = ""

        row = [
            Paragraph(f"<b>{name}</b><br/><font size=5.5 color='#888888'>[Method: {method}]</font>", style_normal),
            Paragraph(val_str, style_bold),
            Paragraph(flag_str, flag_style),
            Paragraph(unit, style_normal),
            Paragraph(ref_str, style_normal),
        ]
        table_data.append(row)

    results_table = Table(
        table_data,
        colWidths=[6.5 * cm, 2.5 * cm, 2 * cm, 2.5 * cm, 4.5 * cm],
        repeatRows=1,
    )
    results_table.setStyle(TableStyle([
        # Header
        ("BACKGROUND", (0, 0), (-1, 0), accent),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, 0), 5),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 5),
        # Body
        ("VALIGN", (0, 1), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 1), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 3),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, HexColor("#cccccc")),
        ("BOX", (0, 0), (-1, -1), 0.5, accent),
        # Alternating row colors
        *[
            ("BACKGROUND", (0, i), (-1, i), HexColor("#f2f6fa") if i % 2 == 0 else white)
            for i in range(1, len(table_data))
        ],
    ]))
    elements.append(results_table)
    elements.append(Spacer(1, 5 * mm))

    # ── Notes ──
    elements.append(HRFlowable(width="100%", thickness=0.5, color=accent))
    elements.append(Spacer(1, 2 * mm))
    elements.append(Paragraph("<b>Please Note</b>", style_section))
    notes = [
        "1. Test results are to be clinically correlated.",
        "2. Storage and discard of biological specimen/materials shall be as per hospital specimen retention policy.",
        "3. Test results are not valid for medico-legal purposes.",
        f"4. In case of any query, please contact {hospital['phone']}.",
    ]
    for n in notes:
        elements.append(Paragraph(n, style_small))
    elements.append(Spacer(1, 4 * mm))

    # ── Signatures ──
    auth_doctor = random.choice(DOCTOR_NAMES)
    sig_data = [
        [
            Paragraph(f"<b>Authorized by</b><br/>{auth_doctor}<br/>Consultant Pathologist", style_normal),
            Paragraph(f"<b>Released by</b><br/>{fake.first_name()}", style_normal),
        ]
    ]
    sig_table = Table(sig_data, colWidths=[9 * cm, 9 * cm])
    sig_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
    ]))
    elements.append(sig_table)
    elements.append(Spacer(1, 3 * mm))

    # ── Footer ──
    elements.append(HRFlowable(width="100%", thickness=0.5, color=gray))
    elements.append(Paragraph(
        f"*** End Of Report ***  |  Printed: {patient['reported'].strftime('%d-%m-%Y %I:%M %p')}  |  "
        f"This is a computer generated report. Signature is not required.",
        ParagraphStyle("Footer", fontSize=6, textColor=gray, alignment=TA_CENTER),
    ))

    doc.build(elements)


def main():
    output_dir = os.path.join(os.path.dirname(__file__), "synthetic_lab_reports")
    os.makedirs(output_dir, exist_ok=True)

    num_reports = 120
    panel_names = list(TEST_PANELS.keys())

    print(f"Generating {num_reports} synthetic lab reports...")
    for i in range(num_reports):
        patient = generate_patient()
        panel_name = random.choice(panel_names)
        panel_data = TEST_PANELS[panel_name]
        hospital = random.choice(HOSPITALS)

        # Clean filename
        safe_panel = panel_name.replace(" ", "_").replace("(", "").replace(")", "")
        filename = f"report_{i+1:03d}_{safe_panel}_{patient['uhid']}.pdf"
        filepath = os.path.join(output_dir, filename)

        build_pdf(patient, panel_name, panel_data, hospital, filepath)

        if (i + 1) % 10 == 0:
            print(f"  Generated {i+1}/{num_reports}")

    print(f"\nDone! {num_reports} reports saved to: {output_dir}")
    # Print breakdown
    print("\nSample files:")
    for f in os.listdir(output_dir)[:5]:
        print(f"  {f}")


if __name__ == "__main__":
    main()
