
import streamlit as st
import json
import hashlib
import tempfile

from pathlib import Path
from PIL import Image

from ocr_extraction import extract_text
from ai_extraction import extract_receipt
from validation import validate_receipt
from database import save_receipt, get_receipts


st.set_page_config(
    page_title="DocIntel AI",
    page_icon="📄",
    layout="wide"
)

st.title("DocIntel AI")
st.caption("Intelligent Document Processing with Local AI")

review_tab, records_tab = st.tabs([
    "Document Review",
    "Approved Records"
])


def document_review():

    uploaded_file = st.file_uploader(
        "Upload a receipt image",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file is None:
        return

    file_bytes = uploaded_file.getvalue()

    document_hash = hashlib.sha256(
        file_bytes
    ).hexdigest()

    filename = Path(uploaded_file.name).name

    left, right = st.columns(2)

    with left:

        st.subheader("Document Preview")

        try:
            st.image(
                uploaded_file,
                caption=filename
            )

        except Exception:
            st.error("Unable to display this image.")
            return

    with right:

        st.subheader("AI Extraction")

        if st.button("Process Receipt", type="primary"):

            st.session_state.pop("extraction", None)

            try:

                with st.spinner("Extracting receipt information..."):

                    with tempfile.TemporaryDirectory() as folder:

                        image_path = Path(folder) / filename
                        image_path.write_bytes(file_bytes)

                        raw_text = extract_text(image_path)

                        prediction = extract_receipt(
                            raw_text
                        ).model_dump()

                        report = validate_receipt(
                            prediction,
                            raw_text
                        )

                        st.session_state["extraction"] = {
                            "hash": document_hash,
                            "prediction": prediction,
                            "report": report,
                            "raw_text": raw_text
                        }

            except Exception as error:

                st.error(f"Extraction failed: {error}")
                return

        extraction = st.session_state.get("extraction")

        if not extraction:
            return

        if extraction["hash"] != document_hash:
            return

        prediction = extraction["prediction"]
        report = extraction["report"]

        with st.expander("Original AI Prediction"):
            st.json(prediction)

        with st.expander("Raw OCR Text"):
            st.text(extraction["raw_text"])

        if report["issues"]:

            st.warning("Human verification required.")

            for issue in report["issues"]:
                st.write(f"- {issue}")

        else:
            st.info("No validation warnings detected. Review all fields.")

        st.subheader("Verify Extracted Information")

        with st.form(key=f"review_{document_hash}"):

            company = st.text_input(
                "Company",
                value=prediction.get("company") or ""
            )

            date = st.text_input(
                "Date",
                value=prediction.get("date") or ""
            )

            address = st.text_area(
                "Address",
                value=prediction.get("address") or ""
            )

            total = st.text_input(
                "Total",
                value=prediction.get("total") or ""
            )

            verified = st.checkbox(
                "I have verified all fields against the receipt."
            )

            submitted = st.form_submit_button(
                "Approve & Save"
            )

        if submitted:

            if not verified:
                st.error("Verify all fields before approving.")
                return

            approved = {
                "company": company.strip(),
                "date": date.strip(),
                "address": address.strip(),
                "total": total.strip()
            }

            corrected_report = validate_receipt(
                approved,
                ""
            )

            blocking_issues = [
                issue
                for issue in corrected_report["issues"]
                if issue != "Zero total requires verification"
            ]

            if blocking_issues:

                for issue in blocking_issues:
                    st.error(issue)

                return

            with tempfile.TemporaryDirectory() as folder:

                image_path = Path(folder) / filename
                image_path.write_bytes(file_bytes)

                saved = save_receipt(
                    image_path,
                    approved,
                    prediction,
                    report["issues"]
                )

            if saved:
                st.success("Receipt approved and saved successfully.")

            else:
                st.warning("Duplicate receipt. Record already exists.")


with review_tab:

    document_review()


with records_tab:

    st.subheader("Approved Receipts")

    records = get_receipts()

    st.metric(
        "Total Approved Receipts",
        len(records)
    )

    if records:

        display_records = [
            {
                "ID": record["id"],
                "Document": record["source_file"],
                "Company": record["company"],
                "Date": record["date"],
                "Address": record["address"],
                "Total": record["total"],
                "Status": record["status"]
            }
            for record in records
        ]

        st.dataframe(display_records)

        st.subheader("Audit Trail")

        selected_id = st.selectbox(
            "Select receipt ID",
            [record["id"] for record in records]
        )

        selected = next(
            record
            for record in records
            if record["id"] == selected_id
        )

        st.write("Original AI Prediction")
        st.json(json.loads(selected["ai_prediction"]))

        st.write("Human-Approved Information")

        st.json({
            field: selected[field]
            for field in [
                "company",
                "date",
                "address",
                "total"
            ]
        })

        st.write("Validation Issues")
        st.json(json.loads(selected["validation_issues"]))

        st.caption(
            f"Approved at: {selected['approved_at']}"
        )

    else:

        st.info("No approved receipts yet.")
