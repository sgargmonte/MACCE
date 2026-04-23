import streamlit as st
from infer import detect_stroke_and_evidence
from logger import save_run

st.set_page_config(page_title="Stroke Detection", layout="wide")
st.title("🧠 Stroke Detection Demo")
st.caption("Offline • Research Use Only")

# -----------------------
# Inputs
# -----------------------
mrn = st.text_input("MRN (optional)")
run_name = st.text_input("Run name / batch label", value="example_run")
text = st.text_area("Paste clinical text:", height=260)

save_raw = st.checkbox(
    "Save raw pasted text (PHI)",
    value=False,
    help="If checked, the pasted text will be saved locally."
)

# -----------------------
# Run inference
# -----------------------
if st.button("Run", type="primary"):
    if not text.strip():
        st.warning("Please paste text.")
    else:
        result = detect_stroke_and_evidence(text)

        # 🔑 save_run NOW RETURNS THE TWO EXCEL PATHS
        full_path, deid_path = save_run(
            result=result,
            mrn=mrn if mrn else None,
            input_text=text if save_raw else None,
            run_name=run_name,
        )

        # -----------------------
        # Display results
        # -----------------------
        st.subheader("Result")
        st.metric("Stroke detected", "YES" if result["stroke"] else "NO")

        st.subheader("Evidence")
        for i, e in enumerate(result["evidence"], 1):
            st.write(f"{i}. {e}")

        st.subheader("Location")
        st.write(result["location"])

        st.subheader("JSON Output")
        st.json(result)

        # -----------------------
        # DOWNLOAD — THIS RUN ONLY
        # -----------------------
        st.divider()
        st.subheader("⬇️ Download results (this run only)")

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="⬇️ Download FULL Excel (PHI)",
                data=full_path.read_bytes(),
                file_name=full_path.name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"download_full_{run_name}",
            )

        with col2:
            st.download_button(
                label="⬇️ Download DE-IDENTIFIED Excel",
                data=deid_path.read_bytes(),
                file_name=deid_path.name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"download_deid_{run_name}",
            )
