import streamlit as st

st.set_page_config(
    page_title="PCORI MACCE Review",
    page_icon="🩺",
    layout="wide",
)

# =========================================================
# SESSION STATE
# =========================================================
defaults = {
    "site": "UTMB",
    "reviewer": "",
    "study_id": "",
    "mrn": "",
    "visit": "Monthly AI Visit 1",
    "intake_complete": False,

    "stroke_reported": "No",
    "stroke_explain": "",
    "stroke_new_notes": "",
    "stroke_result": "Not run",
    "stroke_conf": 0.0,
    "stroke_comment": "",
    "stroke_rationale": "",

    "bleeding_reported": "No",
    "bleeding_explain": "",
    "bleeding_new_notes": "",
    "bleeding_result": "Not run",
    "bleeding_conf": 0.0,
    "bleeding_comment": "",
    "bleeding_rationale": "",

    "mi_reported": "No",
    "mi_explain": "",
    "mi_new_notes": "",
    "baseline_troponin": "",
    "peak_troponin": "",
    "mi_result": "Not run",
    "mi_conf": 0.0,
    "mi_comment": "",
    "mi_rationale": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# =========================================================
# CSS
# =========================================================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(180deg, #f8fafc 0%, #eef2ff 100%);
}

.block-container {
    max-width: 1380px;
    padding-top: 1.2rem;
    padding-bottom: 2rem;
}

.hero {
    background: linear-gradient(135deg, #1e1b4b 0%, #4338ca 60%, #7c3aed 100%);
    border-radius: 24px;
    padding: 30px 34px;
    color: white;
    box-shadow: 0 12px 32px rgba(30, 27, 75, 0.18);
    margin-bottom: 1rem;
}

.hero-title {
    font-size: 2.3rem;
    font-weight: 800;
    margin-bottom: 0.25rem;
}

.hero-subtitle {
    font-size: 1rem;
    color: #e0e7ff;
    margin-bottom: 0.75rem;
}

.hero-chip {
    display: inline-block;
    background: rgba(255,255,255,0.15);
    color: white;
    padding: 0.35rem 0.8rem;
    border-radius: 999px;
    font-size: 0.88rem;
    margin-right: 0.4rem;
    margin-top: 0.2rem;
}

.section-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 22px;
    padding: 1.2rem 1.2rem;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
    margin-bottom: 1rem;
}

.metric-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 20px;
    padding: 18px 20px;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
}

.metric-label {
    color: #64748b;
    font-size: 0.92rem;
    margin-bottom: 0.2rem;
}

.metric-value {
    color: #0f172a;
    font-size: 1.55rem;
    font-weight: 800;
}

.page-title {
    font-size: 2rem;
    font-weight: 800;
    color: #0f172a;
    margin-bottom: 0.25rem;
}

.page-subtitle {
    color: #64748b;
    font-size: 1rem;
    margin-bottom: 1rem;
}

.endpoint-shell {
    padding-top: 0.4rem;
}

.demo-title {
    font-size: 3rem;
    font-weight: 800;
    color: #1e293b;
    margin-bottom: 0.25rem;
}

.demo-subtitle {
    color: #6b7280;
    font-size: 1rem;
    margin-bottom: 1.2rem;
}

.demo-label {
    font-size: 1rem;
    font-weight: 600;
    color: #334155;
    margin-bottom: 0.35rem;
    margin-top: 0.8rem;
}

.info-strip {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 14px 18px;
    margin-bottom: 1rem;
    color: #334155;
}

.output-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
    margin-top: 1rem;
}

.result-good {
    background: #ecfdf5;
    color: #065f46;
    border: 1px solid #a7f3d0;
    padding: 12px 14px;
    border-radius: 12px;
    font-weight: 700;
    margin-bottom: 12px;
}

.result-bad {
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    padding: 12px 14px;
    border-radius: 12px;
    font-weight: 700;
    margin-bottom: 12px;
}

.result-review {
    background: #fff7ed;
    color: #9a3412;
    border: 1px solid #fed7aa;
    padding: 12px 14px;
    border-radius: 12px;
    font-weight: 700;
    margin-bottom: 12px;
}

.endpoint-description {
    background: #f8fafc;
    border-left: 5px solid #8b5cf6;
    padding: 16px 18px;
    border-radius: 10px;
    color: #334155;
    margin-bottom: 1rem;
}

.small-muted {
    color: #64748b;
    font-size: 0.92rem;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# HELPERS
# =========================================================
def require_intake():
    if not st.session_state.intake_complete:
        st.warning("Please complete and save the Home intake page first.")
        return False
    return True


def show_result_box(result: str):
    if result == "Positive":
        st.markdown('<div class="result-good">Likely Event Detected</div>', unsafe_allow_html=True)
    elif result == "Negative":
        st.markdown('<div class="result-bad">No Event Detected</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="result-review">Needs Review</div>', unsafe_allow_html=True)


def simple_model(text: str, task: str):
    t = text.lower().strip()

    if not t:
        return "Needs Review", 0.50, "No new clinical text provided."

    if task == "stroke":
        if any(x in t for x in ["acute infarct", "restricted diffusion", "acute stroke", "ischemic stroke", "new infarct"]):
            return "Positive", 0.91, "Imaging language is consistent with acute ischemic stroke."
        if any(x in t for x in ["no acute infarct", "no acute intracranial abnormality", "chronic infarct"]):
            return "Negative", 0.82, "Text suggests no acute stroke event."

    if task == "bleeding":
        if any(x in t for x in ["bleeding", "hemorrhage", "melena", "hematemesis", "transfusion", "prbc", "drop in hemoglobin"]):
            return "Positive", 0.88, "Clinical note language suggests a bleeding event."
        if any(x in t for x in ["no bleeding", "stable hemoglobin", "denies bleeding"]):
            return "Negative", 0.79, "No clear evidence of bleeding."

    if task == "mi":
        if any(x in t for x in ["nstemi", "stemi", "myocardial infarction", "heart attack", "troponin", "ischemic ecg", "demand ischemia"]):
            return "Positive", 0.84, "Text suggests myocardial injury or infarction."
        if any(x in t for x in ["troponin negative", "normal troponin", "no myocardial infarction"]):
            return "Negative", 0.78, "No clear evidence of myocardial infarction."

    return "Needs Review", 0.60, "Language is mixed or nonspecific. Manual review recommended."


def render_hero():
    st.markdown(
        """
        <div class="hero">
            <div class="hero-title">PCORI MACCE AI Review Platform</div>
            <div class="hero-subtitle">
                Monthly AI-assisted review of ischemic stroke,
                bleeding, and myocardial infarction endpoints.
            </div>
            <span class="hero-chip">Research Use Only</span>
            <span class="hero-chip">Human Adjudication Required</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_context_card():
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.write(f"**Enrollment Site:** {st.session_state.site}")
    with c2:
        st.write(f"**Reviewer:** {st.session_state.reviewer or '-'}")
    with c3:
        st.write(f"**Study ID:** {st.session_state.study_id or '-'}")
    with c4:
        st.write(f"**MRN:** {st.session_state.mrn or '-'}")
    with c5:
        st.write(f"**Visit:** {st.session_state.visit}")
    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.markdown("## MACCE Review")
    page = st.radio(
        "Navigation",
        [
            "Home",
            "Stroke Endpoint",
            "Bleeding Endpoint",
            "Myocardial Infarction Endpoint",
            "MACCE Summary",
        ],
    )
    st.markdown("---")
    st.caption("Monthly AI-assisted endpoint review")

# =========================================================
# HOME PAGE
# =========================================================
def home_page():
    render_hero()

    st.markdown('<div class="page-title">Monthly AI Review Intake</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subtitle">Enter the study context once, then complete the endpoint review pages.</div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.25, 1])

    with left:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Study Context")
        st.session_state.site = st.selectbox(
            "Enrollment Site *",
            ["UTMB", "Montefiore", "Other"],
            index=["UTMB", "Montefiore", "Other"].index(st.session_state.site),
        )
        st.session_state.reviewer = st.text_input(
            "Who is completing this review? *",
            value=st.session_state.reviewer,
            placeholder="Enter reviewer name",
        )
        st.session_state.study_id = st.text_input(
            "Study ID *",
            value=st.session_state.study_id,
            placeholder="Enter study ID",
        )
        st.session_state.mrn = st.text_input(
            "MRN *",
            value=st.session_state.mrn,
            placeholder="Enter MRN",
        )

        visit_options = [
            "Monthly AI Visit 1",
            "Monthly AI Visit 2",
            "Monthly AI Visit 3",
            "Monthly AI Visit 4",
            "Monthly AI Visit 5",
            "Monthly AI Visit 6",
        ]
        st.session_state.visit = st.selectbox(
            "Monthly AI Visit *",
            visit_options,
            index=visit_options.index(st.session_state.visit),
        )

        c1, c2 = st.columns([1, 1])
        with c1:
            if st.button("Save intake", use_container_width=True):
                if (
                    st.session_state.reviewer.strip()
                    and st.session_state.study_id.strip()
                    and st.session_state.mrn.strip()
                ):
                    st.session_state.intake_complete = True
                    st.success("Intake saved. Continue to the endpoint pages.")
                else:
                    st.error("Please complete reviewer name, study ID, and MRN.")
        with c2:
            if st.button("Clear intake", use_container_width=True):
                st.session_state.site = "UTMB"
                st.session_state.reviewer = ""
                st.session_state.study_id = ""
                st.session_state.mrn = ""
                st.session_state.visit = "Monthly AI Visit 1"
                st.session_state.intake_complete = False
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Workflow")
        st.markdown(
            """
            1. Save the monthly review intake.  
            2. Review **Stroke Endpoint**.  
            3. Review **Bleeding Endpoint**.  
            4. Review **Myocardial Infarction Endpoint**.  
            5. Confirm the final composite result on **MACCE Summary**.
            """
        )
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("### Review Status")
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Stroke</div><div class="metric-value">{st.session_state.stroke_result}</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Bleeding</div><div class="metric-value">{st.session_state.bleeding_result}</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Myocardial Infarction</div><div class="metric-value">{st.session_state.mi_result}</div></div>',
            unsafe_allow_html=True,
        )
    with m4:
        macce_yes = "Positive" in [
            st.session_state.stroke_result,
            st.session_state.bleeding_result,
            st.session_state.mi_result,
        ]
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">MACCE</div><div class="metric-value">{"YES" if macce_yes else "NO / Pending"}</div></div>',
            unsafe_allow_html=True,
        )

# =========================================================
# ENDPOINT PAGES
# =========================================================
def stroke_page():
    st.markdown('<div class="endpoint-shell">', unsafe_allow_html=True)
    st.markdown('<div class="demo-title">🧠 Stroke Detection Demo</div>', unsafe_allow_html=True)
    st.markdown('<div class="demo-subtitle">Offline • Research Use Only</div>', unsafe_allow_html=True)

    if not require_intake():
        return

    st.markdown(
        """
        <div class="endpoint-description">
        <b>Ischemic Stroke Endpoint:</b> New-onset neurological symptoms lasting ≥24 hours,
        cognitive decline, imaging, and autopsy. Use this page to review reported events,
        paste new neurological imaging notes, and run AI-assisted adjudication.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="info-strip">
        <b>Site:</b> {st.session_state.site} &nbsp;&nbsp;&nbsp;
        <b>Reviewer:</b> {st.session_state.reviewer or "-"} &nbsp;&nbsp;&nbsp;
        <b>Study ID:</b> {st.session_state.study_id or "-"} &nbsp;&nbsp;&nbsp;
        <b>MRN:</b> {st.session_state.mrn or "-"} &nbsp;&nbsp;&nbsp;
        <b>Visit:</b> {st.session_state.visit}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="demo-label">Have any ischemic stroke (confirmed or suspected) been reported to study staff?</div>', unsafe_allow_html=True)
    st.session_state.stroke_reported = st.radio(
        "",
        ["Yes", "No"],
        horizontal=True,
        index=0 if st.session_state.stroke_reported == "Yes" else 1,
        key="stroke_reported_radio"
    )

    st.markdown('<div class="demo-label">If YES, please explain</div>', unsafe_allow_html=True)
    st.session_state.stroke_explain = st.text_input(
        "",
        value=st.session_state.stroke_explain,
        placeholder="Enter any reported stroke details",
        key="stroke_explain_input"
    )

    st.markdown('<div class="demo-label">EPIC Chart Review - Ischemic Stroke</div>', unsafe_allow_html=True)
    st.caption("Please paste any NEW neurological imaging notes found AFTER the previous Monthly AI Review.")

    st.session_state.stroke_new_notes = st.text_area(
        "",
        value=st.session_state.stroke_new_notes,
        height=260,
        placeholder="Paste CT, MRI, CTA, or MRA report text here...",
        key="stroke_notes_area"
    )

    c1, c2 = st.columns([1, 5])
    with c1:
        if st.button("Run", key="run_stroke"):
            result, conf, rationale = simple_model(st.session_state.stroke_new_notes, "stroke")
            st.session_state.stroke_result = result
            st.session_state.stroke_conf = conf
            st.session_state.stroke_rationale = rationale

    st.markdown('<div class="output-card">', unsafe_allow_html=True)
    st.subheader("AI Output")
    show_result_box(st.session_state.get("stroke_result", "Not run"))
    st.progress(float(st.session_state.get("stroke_conf", 0.0)))
    st.write(f"**Confidence:** {st.session_state.get('stroke_conf', 0.0):.2f}")
    st.write(f"**Rationale:** {st.session_state.get('stroke_rationale', 'Run analysis to generate output.')}")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="output-card">', unsafe_allow_html=True)
    st.subheader("Adjudication")
    st.radio(
        "Decision",
        ["Confirm", "Reject", "Needs second review"],
        key="stroke_decision"
    )
    st.session_state.stroke_comment = st.text_area(
        "Reviewer comment",
        value=st.session_state.stroke_comment,
        placeholder="Enter reviewer notes here...",
        height=120,
        key="stroke_comment_box"
    )
    if st.button("Save Stroke Adjudication", key="save_stroke"):
        st.success("Stroke adjudication saved.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def bleeding_page():
    st.markdown('<div class="endpoint-shell">', unsafe_allow_html=True)
    st.markdown('<div class="demo-title">🩸 Bleeding Detection Demo</div>', unsafe_allow_html=True)
    st.markdown('<div class="demo-subtitle">Offline • Research Use Only</div>', unsafe_allow_html=True)

    if not require_intake():
        return

    st.markdown(
        """
        <div class="endpoint-description">
        <b>Bleeding Safety Endpoint:</b> Fatal bleeding, and/or symptomatic bleeding in a critical area
        or organ, such as intracranial, intraspinal, intraocular, retroperitoneal, intra-articular or
        pericardial, or intramuscular with compartment syndrome, and/or bleeding causing a fall in
        hemoglobin levels of 1.24 mmol/L (20 g/L or greater) or more, or leading to a transfusion of
        2 U or more of whole blood or red cells.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="info-strip">
        <b>Site:</b> {st.session_state.site} &nbsp;&nbsp;&nbsp;
        <b>Reviewer:</b> {st.session_state.reviewer or "-"} &nbsp;&nbsp;&nbsp;
        <b>Study ID:</b> {st.session_state.study_id or "-"} &nbsp;&nbsp;&nbsp;
        <b>MRN:</b> {st.session_state.mrn or "-"} &nbsp;&nbsp;&nbsp;
        <b>Visit:</b> {st.session_state.visit}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="demo-label">Have any bleeding events been reported to study staff?</div>', unsafe_allow_html=True)
    st.session_state.bleeding_reported = st.radio(
        "",
        ["Yes", "No"],
        horizontal=True,
        index=0 if st.session_state.bleeding_reported == "Yes" else 1,
        key="bleeding_reported_radio"
    )

    st.markdown('<div class="demo-label">If YES, please explain</div>', unsafe_allow_html=True)
    st.session_state.bleeding_explain = st.text_input(
        "",
        value=st.session_state.bleeding_explain,
        placeholder="Enter any reported bleeding details",
        key="bleeding_explain_input"
    )

    st.markdown('<div class="demo-label">EPIC Chart Review - Bleeding</div>', unsafe_allow_html=True)
    st.caption("Suggested keywords: bleeding, bleed, bled, hemorrhage, transfusion, transfuse, prbc, hemoglobin.")

    st.session_state.bleeding_new_notes = st.text_area(
        "",
        value=st.session_state.bleeding_new_notes,
        height=260,
        placeholder="Please paste any NEW notes found AFTER the previous Monthly AI Review...",
        key="bleeding_notes_area"
    )

    c1, c2 = st.columns([1, 5])
    with c1:
        if st.button("Run", key="run_bleeding"):
            result, conf, rationale = simple_model(st.session_state.bleeding_new_notes, "bleeding")
            st.session_state.bleeding_result = result
            st.session_state.bleeding_conf = conf
            st.session_state.bleeding_rationale = rationale

    st.markdown('<div class="output-card">', unsafe_allow_html=True)
    st.subheader("AI Output")
    show_result_box(st.session_state.get("bleeding_result", "Not run"))
    st.progress(float(st.session_state.get("bleeding_conf", 0.0)))
    st.write(f"**Confidence:** {st.session_state.get('bleeding_conf', 0.0):.2f}")
    st.write(f"**Rationale:** {st.session_state.get('bleeding_rationale', 'Run analysis to generate output.')}")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="output-card">', unsafe_allow_html=True)
    st.subheader("Adjudication")
    st.radio(
        "Decision",
        ["Confirm", "Reject", "Needs second review"],
        key="bleeding_decision"
    )
    st.session_state.bleeding_comment = st.text_area(
        "Reviewer comment",
        value=st.session_state.bleeding_comment,
        placeholder="Enter reviewer notes here...",
        height=120,
        key="bleeding_comment_box"
    )
    if st.button("Save Bleeding Adjudication", key="save_bleeding"):
        st.success("Bleeding adjudication saved.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def mi_page():
    st.markdown('<div class="endpoint-shell">', unsafe_allow_html=True)
    st.markdown('<div class="demo-title">❤️ Myocardial Infarction Detection Demo</div>', unsafe_allow_html=True)
    st.markdown('<div class="demo-subtitle">Offline • Research Use Only</div>', unsafe_allow_html=True)

    if not require_intake():
        return

    st.markdown(
        """
        <div class="endpoint-description">
        <b>Myocardial Infarction Endpoint:</b> Troponin elevation plus ≥1 of the following:
        ischemic symptoms, new ischemic ECG changes, imaging or angiographic evidence, or pathological findings.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="info-strip">
        <b>Site:</b> {st.session_state.site} &nbsp;&nbsp;&nbsp;
        <b>Reviewer:</b> {st.session_state.reviewer or "-"} &nbsp;&nbsp;&nbsp;
        <b>Study ID:</b> {st.session_state.study_id or "-"} &nbsp;&nbsp;&nbsp;
        <b>MRN:</b> {st.session_state.mrn or "-"} &nbsp;&nbsp;&nbsp;
        <b>Visit:</b> {st.session_state.visit}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="demo-label">Have any MI or cardiac events been reported to study staff?</div>', unsafe_allow_html=True)
    st.session_state.mi_reported = st.radio(
        "",
        ["Yes", "No"],
        horizontal=True,
        index=0 if st.session_state.mi_reported == "Yes" else 1,
        key="mi_reported_radio"
    )

    st.markdown('<div class="demo-label">If YES, please explain</div>', unsafe_allow_html=True)
    st.session_state.mi_explain = st.text_input(
        "",
        value=st.session_state.mi_explain,
        placeholder="Enter any reported MI or cardiac event details",
        key="mi_explain_input"
    )

    st.markdown('<div class="demo-label">EPIC Chart Review - Myocardial Infarction</div>', unsafe_allow_html=True)
    st.caption("Suggested keywords: MI, heart attack, NSTEMI, STEMI, myocardial infarction, troponin, ECG.")

    st.session_state.mi_new_notes = st.text_area(
        "",
        value=st.session_state.mi_new_notes,
        height=240,
        placeholder="Please paste any NEW notes found AFTER the previous Monthly AI Review...",
        key="mi_notes_area"
    )

    c1, c2 = st.columns(2)
    with c1:
        st.session_state.baseline_troponin = st.text_input(
            "Baseline preoperative Troponin",
            value=st.session_state.baseline_troponin,
            placeholder="Enter baseline value",
            key="baseline_trop"
        )
    with c2:
        st.session_state.peak_troponin = st.text_input(
            "Highest Troponin within the past 30 days",
            value=st.session_state.peak_troponin,
            placeholder="Enter highest value",
            key="peak_trop"
        )

    c1, c2 = st.columns([1, 5])
    with c1:
        if st.button("Run", key="run_mi"):
            combined = (
                f"{st.session_state.mi_new_notes} "
                f"baseline troponin {st.session_state.baseline_troponin} "
                f"peak troponin {st.session_state.peak_troponin}"
            )
            result, conf, rationale = simple_model(combined, "mi")
            st.session_state.mi_result = result
            st.session_state.mi_conf = conf
            st.session_state.mi_rationale = rationale

    st.markdown('<div class="output-card">', unsafe_allow_html=True)
    st.subheader("AI Output")
    show_result_box(st.session_state.get("mi_result", "Not run"))
    st.progress(float(st.session_state.get("mi_conf", 0.0)))
    st.write(f"**Confidence:** {st.session_state.get('mi_conf', 0.0):.2f}")
    st.write(f"**Rationale:** {st.session_state.get('mi_rationale', 'Run analysis to generate output.')}")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="output-card">', unsafe_allow_html=True)
    st.subheader("Adjudication")
    st.radio(
        "Decision",
        ["Confirm", "Reject", "Needs second review"],
        key="mi_decision"
    )
    st.session_state.mi_comment = st.text_area(
        "Reviewer comment",
        value=st.session_state.mi_comment,
        placeholder="Enter reviewer notes here...",
        height=120,
        key="mi_comment_box"
    )
    if st.button("Save MI Adjudication", key="save_mi"):
        st.success("Myocardial infarction adjudication saved.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# MACCE SUMMARY
# =========================================================
def macce_page():
    st.markdown('<div class="page-title">📊 MACCE Summary</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subtitle">Composite review across ischemic stroke, bleeding, and myocardial infarction endpoints.</div>',
        unsafe_allow_html=True,
    )

    if not require_intake():
        return

    render_context_card()

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Stroke</div><div class="metric-value">{st.session_state.stroke_result}</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Bleeding</div><div class="metric-value">{st.session_state.bleeding_result}</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Myocardial Infarction</div><div class="metric-value">{st.session_state.mi_result}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    macce_yes = "Positive" in [
        st.session_state.stroke_result,
        st.session_state.bleeding_result,
        st.session_state.mi_result,
    ]
    if macce_yes:
        st.markdown('<div class="result-good">MACCE = YES</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="result-bad">MACCE = NO / Pending</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Reviewer Notes")
    st.write(f"**Stroke:** {st.session_state.stroke_comment or '-'}")
    st.write(f"**Bleeding:** {st.session_state.bleeding_comment or '-'}")
    st.write(f"**Myocardial Infarction:** {st.session_state.mi_comment or '-'}")
    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# ROUTING
# =========================================================
if page == "Home":
    home_page()
elif page == "Stroke Endpoint":
    stroke_page()
elif page == "Bleeding Endpoint":
    bleeding_page()
elif page == "Myocardial Infarction Endpoint":
    mi_page()
elif page == "MACCE Summary":
    macce_page()