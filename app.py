
import os
import uuid
import streamlit as st
from datetime import date

from sample_data import (
    get_demo_patients,
    get_demo_medications,
    get_demo_timeline
)

from encryption import encrypt_file
from ocr import extract_text_from_bytes
from ai_engine import generate_ai_response


# =====================================================
# 1. CONFIGURATION
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
ENCRYPTED_DIR = os.path.join(BASE_DIR, "encrypted_files")
CSS_PATH = os.path.join(BASE_DIR, "styles.css")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(ENCRYPTED_DIR, exist_ok=True)

st.set_page_config(
    page_title="RxPreserve",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. LOAD PROFESSIONAL CSS
# =====================================================

try:
    with open(CSS_PATH, "r", encoding="utf-8") as css_file:
        st.markdown(
            f"<style>{css_file.read()}</style>",
            unsafe_allow_html=True
        )
except FileNotFoundError:
    st.error("styles.css not found. Create it in the RxPreserve folder.")


# =====================================================
# 3. SESSION STATE
# =====================================================

if "patients" not in st.session_state:
    st.session_state.patients = get_demo_patients()

if "medications" not in st.session_state:
    st.session_state.medications = get_demo_medications()

if "timeline" not in st.session_state:
    st.session_state.timeline = get_demo_timeline()

if "documents" not in st.session_state:
    st.session_state.documents = []

if "last_report_text" not in st.session_state:
    st.session_state.last_report_text = ""

if "last_report_name" not in st.session_state:
    st.session_state.last_report_name = ""


patients = st.session_state.patients
medications = st.session_state.medications
timeline = st.session_state.timeline
documents = st.session_state.documents


# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def patient_options():
    return {
        f'{p["name"]} ({p["patient_id"]})': p["patient_id"]
        for p in st.session_state.patients
    }


def get_patient_name(patient_id):
    for patient in st.session_state.patients:
        if patient["patient_id"] == patient_id:
            return patient["name"]
    return "Unknown Patient"


def metric_card(label, value, icon):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{icon} {label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def delete_patient(patient_id):

    st.session_state.patients = [
        p for p in st.session_state.patients
        if p["patient_id"] != patient_id
    ]

    st.session_state.medications = [
        m for m in st.session_state.medications
        if m["patient_id"] != patient_id
    ]

    st.session_state.timeline = [
        t for t in st.session_state.timeline
        if t["patient_id"] != patient_id
    ]

    remaining_documents = []

    for doc in st.session_state.documents:

        if doc.get("patient_id") == patient_id:

            encrypted_path = os.path.join(
                ENCRYPTED_DIR,
                doc["encrypted_name"]
            )

            if os.path.isfile(encrypted_path):
                os.remove(encrypted_path)

        else:
            remaining_documents.append(doc)

    st.session_state.documents = remaining_documents


# =====================================================
# 5. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("# 🏥 RxPreserve")
    st.caption("PRIVATE EDGE-AI MEDICAL LOG")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Patients",
            "Medications",
            "Medical Timeline",
            "Documents",
            "AI Assistant",
            "About"
        ]
    )

    st.divider()

    st.markdown("### 🔐 Security Status")
    st.success("Local encryption enabled")

    st.markdown("### 🤖 AI Engine")
    st.info("Ollama • Llama 3.2")

    st.caption("RxPreserve | Phase 1")


# =====================================================
# 6. APPLICATION HEADER
# =====================================================

st.markdown(
    """
    <h1 style="color:#14213D; font-size:36px;">
        RxPreserve
    </h1>
    <p style="color:#52647A; font-size:15px;">
        Your private medical records and medication management system
    </p>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 7. DASHBOARD
# =====================================================

if page == "Dashboard":

    st.markdown("## Welcome to RxPreserve 👋")

    st.write(
        "Manage patient records, medications, medical documents "
        "and AI-powered summaries from one dashboard."
    )

    c1, c2, c3, c4 = st.columns(4)

    active_count = sum(
        1 for m in medications
        if m.get("status", "").lower() == "active"
    )

    with c1:
        metric_card("Patients", len(patients), "👥")

    with c2:
        metric_card("Active Medications", active_count, "💊")

    with c3:
        metric_card("Timeline Events", len(timeline), "📅")

    with c4:
        metric_card("Encrypted Documents", len(documents), "🔒")

    st.write("")

    left, right = st.columns([1.2, 1])

    with left:

        st.markdown("### 👥 Recent Patients")

        if patients:

            st.dataframe(
                [
                    {
                        "Patient ID": p["patient_id"],
                        "Name": p["name"],
                        "Age": p["age"],
                        "Condition": p["condition"]
                    }
                    for p in patients
                ],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No patient records available.")

    with right:

        st.markdown("### 🔒 Privacy Overview")

        st.success("Document encryption is available.")

        st.info(
            "Uploaded files are encrypted before "
            "being stored locally."
        )

        st.warning(
            "Patient records use temporary session memory. "
            "Database storage is planned for Phase 2."
        )

    st.markdown("### 📅 Recent Medical Activity")

    recent_events = sorted(
        timeline,
        key=lambda x: x.get("event_date", ""),
        reverse=True
    )

    for event in recent_events[:5]:

        st.markdown(f"**{event.get('event', 'Medical event')}**")

        st.write(event.get("details", ""))

        st.caption(
            f"📅 {event.get('event_date', '')} | "
            f"{get_patient_name(event.get('patient_id', ''))}"
        )

        st.divider()


# =====================================================
# 8. PATIENT MANAGEMENT
# =====================================================

elif page == "Patients":

    st.markdown("## 👥 Patient Management")

    tab1, tab2 = st.tabs(
        ["View / Delete Patients", "Add New Patient"]
    )

    # VIEW AND DELETE PATIENTS

    with tab1:

        if patients:

            for patient in patients:

                with st.expander(
                    f'{patient["name"]} • {patient["patient_id"]}'
                ):

                    c1, c2 = st.columns(2)

                    with c1:

                        st.write("**Age:**", patient["age"])
                        st.write("**Gender:**", patient["gender"])
                        st.write(
                            "**Blood Group:**",
                            patient["blood_group"]
                        )

                    with c2:

                        st.write("**Phone:**", patient["phone"])
                        st.write(
                            "**Condition:**",
                            patient["condition"]
                        )
                        st.write(
                            "**Created:**",
                            patient["created_at"]
                        )

            st.divider()

            st.markdown("### 🗑️ Delete Patient")

            options = patient_options()

            selected_patient = st.selectbox(
                "Select patient to delete",
                list(options.keys()),
                key="delete_patient_select"
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this patient "
                "and their associated records.",
                key="confirm_patient_delete"
            )

            if st.button("🗑️ Delete Patient"):

                if confirm_delete:

                    delete_patient(options[selected_patient])

                    st.success(
                        "Patient and associated records deleted!"
                    )

                    st.rerun()

                else:
                    st.warning("Please confirm before deleting.")

        else:
            st.info("No patients available.")

    # ADD NEW PATIENT

    with tab2:

        st.markdown("### ➕ Add New Patient")

        with st.form("add_patient_form", clear_on_submit=True):

            name = st.text_input(
                "Full Name",
                placeholder="Enter patient full name"
            )

            c1, c2 = st.columns(2)

            with c1:

                age = st.number_input(
                    "Age",
                    min_value=0,
                    max_value=120,
                    value=20
                )

                gender = st.selectbox(
                    "Gender",
                    ["Male", "Female", "Other"]
                )

                blood_group = st.selectbox(
                    "Blood Group",
                    [
                        "Unknown", "A+", "A-", "B+", "B-",
                        "O+", "O-", "AB+", "AB-"
                    ]
                )

            with c2:

                phone = st.text_input(
                    "Phone Number",
                    placeholder="Enter phone number"
                )

                condition = st.text_input(
                    "Recorded Medical Condition",
                    placeholder="Enter condition or Not recorded"
                )

            submitted = st.form_submit_button(
                "➕ Add Patient",
                use_container_width=True
            )

            if submitted:

                if not name.strip():

                    st.error("Please enter the patient's name.")

                else:

                    new_patient = {
                        "patient_id": "RX" + uuid.uuid4().hex[:6].upper(),
                        "name": name.strip(),
                        "age": age,
                        "gender": gender,
                        "blood_group": blood_group,
                        "phone": phone.strip(),
                        "condition": condition.strip() or "Not recorded",
                        "created_at": str(date.today())
                    }

                    st.session_state.patients.append(new_patient)

                    st.success("Patient added successfully!")

                    st.rerun()


# =====================================================
# 9. MEDICATION MANAGEMENT
# =====================================================

elif page == "Medications":

    st.markdown("## 💊 Medication Tracker")

    tab1, tab2 = st.tabs(
        ["View Medications", "Add Medication"]
    )

    with tab1:

        if medications:

            st.dataframe(
                [
                    {
                        "Patient": get_patient_name(m["patient_id"]),
                        "Medicine": m["medicine"],
                        "Dosage": m["dosage"],
                        "Frequency": m["frequency"],
                        "Duration": m["duration"],
                        "Status": m["status"]
                    }
                    for m in medications
                ],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No medication records found.")

    with tab2:

        options = patient_options()

        if options:

            with st.form("medication_form"):

                selected_patient = st.selectbox(
                    "Select Patient",
                    list(options.keys())
                )

                medicine = st.text_input("Medicine Name")
                dosage = st.text_input("Dosage")
                frequency = st.text_input("Frequency")
                duration = st.text_input("Duration")

                status = st.selectbox(
                    "Status",
                    ["Active", "Completed", "Stopped"]
                )

                submitted = st.form_submit_button(
                    "➕ Add Medication"
                )

                if submitted:

                    if not medicine.strip():

                        st.error("Enter a medicine name.")

                    else:

                        st.session_state.medications.append(
                            {
                                "patient_id": options[selected_patient],
                                "medicine": medicine.strip(),
                                "dosage": dosage.strip(),
                                "frequency": frequency.strip(),
                                "duration": duration.strip(),
                                "status": status
                            }
                        )

                        st.success("Medication added successfully!")
                        st.rerun()

        else:
            st.warning("Add a patient first.")


# =====================================================
# 10. MEDICAL TIMELINE
# =====================================================

elif page == "Medical Timeline":

    st.markdown("## 📅 Medical Timeline")

    options = patient_options()

    if options:

        selected_patient = st.selectbox(
            "Select Patient",
            list(options.keys()),
            key="timeline_patient"
        )

        selected_id = options[selected_patient]

        patient_events = [
            event for event in timeline
            if event["patient_id"] == selected_id
        ]

        st.markdown("### Medical History")

        if patient_events:

            patient_events = sorted(
                patient_events,
                key=lambda x: x["event_date"],
                reverse=True
            )

            for event in patient_events:

                st.markdown(f"### 📌 {event['event']}")
                st.write(event["details"])
                st.caption(f"📅 {event['event_date']}")
                st.divider()

        else:
            st.info("No timeline events found.")

        st.markdown("### Add Timeline Event")

        with st.form("timeline_form"):

            event_name = st.text_input("Event Title")
            event_details = st.text_area("Event Description")

            event_date = st.date_input(
                "Event Date",
                value=date.today()
            )

            submitted = st.form_submit_button(
                "➕ Add Timeline Event"
            )

            if submitted:

                if not event_name.strip():

                    st.error("Enter an event title.")

                else:

                    st.session_state.timeline.append(
                        {
                            "patient_id": selected_id,
                            "event": event_name.strip(),
                            "details": event_details.strip(),
                            "event_date": str(event_date)
                        }
                    )

                    st.success("Timeline event added!")
                    st.rerun()

    else:
        st.warning("Add a patient first.")


# =====================================================
# 11. DOCUMENT UPLOAD AND ENCRYPTION
# =====================================================

elif page == "Documents":

    st.markdown("## 📁 Medical Documents")

    st.write(
        "Upload medical PDF reports and images. "
        "Files are encrypted before being saved locally."
    )

    options = patient_options()

    selected_patient_id = None

    if options:

        selected_patient = st.selectbox(
            "Associate document with patient",
            list(options.keys()),
            key="document_patient"
        )

        selected_patient_id = options[selected_patient]

    uploaded_file = st.file_uploader(
        "Upload Medical Document",
        type=["pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file:

        st.info(f"Selected file: {uploaded_file.name}")

        if uploaded_file.type.startswith("image/"):

            st.image(
                uploaded_file,
                caption="Selected medical image",
                width=350
            )

        if st.button("🔒 Encrypt and Save Document"):

            try:

                file_bytes = uploaded_file.getvalue()

                safe_name = os.path.basename(uploaded_file.name)

                encrypted_name = (
                    uuid.uuid4().hex[:10] + "_" + safe_name + ".enc"
                )

                encrypted_path = os.path.join(
                    ENCRYPTED_DIR,
                    encrypted_name
                )

                encrypted_bytes = encrypt_file(file_bytes)

                with open(encrypted_path, "wb") as file:
                    file.write(encrypted_bytes)

                document_info = {
                    "name": safe_name,
                    "encrypted_name": encrypted_name,
                    "type": uploaded_file.type,
                    "patient_id": selected_patient_id
                }

                st.session_state.documents.append(document_info)

                if safe_name.lower().endswith(".pdf"):

                    try:

                        extracted_text = extract_text_from_bytes(
                            file_bytes
                        )

                        st.session_state.last_report_text = (
                            extracted_text or ""
                        )

                        st.session_state.last_report_name = safe_name

                        if extracted_text.strip():

                            st.success("PDF text extracted successfully!")

                        else:

                            st.warning(
                                "No selectable PDF text found. "
                                "It may be a scanned document."
                            )

                    except Exception as pdf_error:

                        st.warning(
                            f"PDF text extraction failed: {pdf_error}"
                        )

                st.success(
                    "Document encrypted and saved successfully!"
                )

            except Exception as error:

                st.error(f"Document processing failed: {error}")

    st.markdown("### 🔐 Stored Documents")

    if documents:

        st.dataframe(
            [
                {
                    "Original File": d["name"],
                    "Encrypted File": d["encrypted_name"],
                    "Type": d["type"],
                    "Patient ID": d.get("patient_id") or "Not assigned"
                }
                for d in documents
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No encrypted documents uploaded yet.")


# =====================================================
# 12. AI ASSISTANT
# =====================================================

elif page == "AI Assistant":

    st.markdown("## 🤖 RxPreserve AI Assistant")

    st.write(
        "Generate summaries of recorded patient information "
        "using your local Ollama Llama 3.2 model."
    )

    st.success("Local AI Engine: Llama 3.2")

    tab1, tab2 = st.tabs(
        ["Patient Summary", "Medical Report Summary"]
    )

    with tab1:

        options = patient_options()

        if options:

            selected_patient = st.selectbox(
                "Choose Patient",
                list(options.keys()),
                key="ai_patient"
            )

            selected_id = options[selected_patient]

            patient = next(
                p for p in patients
                if p["patient_id"] == selected_id
            )

            patient_meds = [
                m for m in medications
                if m["patient_id"] == selected_id
            ]

            patient_events = [
                t for t in timeline
                if t["patient_id"] == selected_id
            ]

            if st.button("✨ Generate Patient Summary"):

                prompt = f"""
You are a medical-record organization assistant.

Summarize the following synthetic patient records.

Patient:
{patient}

Medications:
{patient_meds}

Medical Timeline:
{patient_events}

Include:
1. Patient overview.
2. Recorded medications.
3. Timeline highlights.
4. Important recorded observations.

Do not diagnose or recommend treatment.
Do not invent missing information.
Clearly state when information is unavailable.
"""

                with st.spinner(
                    "Local AI is preparing the summary..."
                ):

                    try:

                        summary = generate_ai_response(prompt)

                        st.markdown("### AI-Generated Summary")
                        st.write(summary)

                    except Exception as error:

                        st.error(f"AI error: {error}")

        else:
            st.warning("Add a patient first.")

    with tab2:

        report_text = st.session_state.last_report_text

        if report_text.strip():

            st.info(
                "Latest uploaded report: "
                + st.session_state.last_report_name
            )

            if st.button("✨ Summarize Medical Report"):

                prompt = f"""
Summarize this medical report in simple language.

Include:
1. Report overview.
2. Important recorded values.
3. Mentioned conditions.
4. Important observations.

Do not diagnose.
Do not recommend treatment.
Do not invent information.

Medical Report:
{report_text}
"""

                with st.spinner("AI is summarizing the report..."):

                    try:

                        summary = generate_ai_response(prompt)

                        st.markdown("### Medical Report Summary")
                        st.write(summary)

                    except Exception as error:

                        st.error(f"AI error: {error}")

        else:

            st.info(
                "Upload a text-based PDF in Documents first."
            )

    st.caption(
        "AI summaries organize existing records only. "
        "They are not medical diagnoses or treatment advice."
    )


# =====================================================
# 13. ABOUT
# =====================================================

elif page == "About":

    st.markdown("## About RxPreserve")

    st.write(
        "RxPreserve is a private medical record management "
        "and medication timeline application powered by local AI."
    )

    st.markdown("### Technologies Used")

    st.markdown("""
    - Python
    - Streamlit
    - Ollama Llama 3.2
    - Cryptography
    - PyMuPDF
    - Pandas
    - NumPy
    """)

    st.markdown("### Main Features")

    st.markdown("""
    1. Patient Management
    2. Medication Tracking
    3. Medical Timeline
    4. PDF and Image Upload
    5. PDF Text Extraction
    6. AI Medical Summaries
    7. Encrypted Document Storage
    8. Synthetic Demo Data
    """)

    st.warning(
        "Phase 1 uses temporary session memory. "
        "Database storage will be implemented in Phase 2."
    )

    st.info(
        "This is an academic demonstration project. "
        "Use synthetic data only."
    )


# =====================================================
# 14. FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        color:#64748B;
        padding:15px;
        font-size:13px;
    ">
        RxPreserve | Private Edge-AI Medical Log |
        Academic Demonstration Project
    </div>
    """,
    unsafe_allow_html=True
)
