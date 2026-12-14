
import os
import tempfile
from datetime import datetime

import streamlit as st

from authentication.gmail_auth import authenticate_gmail
from email_engine.email_reader import fetch_emails

from ai_engine.email_analyzer import analyze_selected_emails
from report_engine.pdf_generator import generate_pdf_report


st.set_page_config(
    page_title="MailMate AI",
    page_icon="📧",
    layout="wide"
)

st.title("📧 MailMate AI")
st.subheader("Your Personal AI Email Assistant")

st.write(
    "Connect Gmail, select emails and generate detailed "
    "AI-powered analysis reports."
)


# -----------------------------------------
# SESSION STATE
# -----------------------------------------

if "gmail_service" not in st.session_state:
    st.session_state.gmail_service = None

if "emails" not in st.session_state:
    st.session_state.emails = []

if "pdf_report" not in st.session_state:
    st.session_state.pdf_report = None

if "report_selection_ids" not in st.session_state:
    st.session_state.report_selection_ids = []


# -----------------------------------------
# CONNECT GMAIL
# -----------------------------------------

if st.button("🔗 Connect Gmail"):

    try:
        with st.spinner("Connecting to Gmail..."):

            service = authenticate_gmail()
            emails = fetch_emails(service)

            st.session_state.gmail_service = service
            st.session_state.emails = emails

            st.session_state.pdf_report = None
            st.session_state.report_selection_ids = []

        st.success("Gmail connected successfully!")

    except Exception as e:
        st.error(f"Something went wrong: {e}")


# -----------------------------------------
# REFRESH INBOX
# -----------------------------------------

if st.session_state.gmail_service:

    if st.button("🔄 Refresh Inbox"):

        try:
            with st.spinner("Fetching latest emails..."):

                emails = fetch_emails(
                    st.session_state.gmail_service
                )

                st.session_state.emails = emails
                st.session_state.pdf_report = None
                st.session_state.report_selection_ids = []

            st.success("Inbox refreshed!")

        except Exception as e:
            st.error(f"Unable to refresh inbox: {e}")


# -----------------------------------------
# EMAIL SELECTION
# -----------------------------------------

if st.session_state.emails:

    st.divider()
    st.header("📥 Your Inbox")

    st.write(
        "Select the emails you want MailMate AI to analyse."
    )

    # Select all / clear selection
    col1, col2, col3 = st.columns([1, 1, 3])

    with col1:
        if st.button("☑️ Select All"):
            for email in st.session_state.emails:
                key = f"select_{email['id']}"
                st.session_state[key] = True

    with col2:
        if st.button("Clear Selection"):
            for email in st.session_state.emails:
                key = f"select_{email['id']}"
                st.session_state[key] = False

    # Display emails with selection checkboxes
    for index, email in enumerate(st.session_state.emails):

        email_id = email["id"]
        checkbox_key = f"select_{email_id}"

        col1, col2 = st.columns([1, 12])

        with col1:
            st.checkbox(
                "Select",
                key=checkbox_key,
                label_visibility="collapsed"
            )

        with col2:
            with st.expander(
                f"📩 {email.get('subject', 'No Subject')} "
                f"— {email.get('sender', 'Unknown')}"
            ):

                st.write("**Sender:**", email.get("sender"))
                st.write("**Date:**", email.get("date"))

                st.divider()

                st.write("**Email Content:**")

                st.text(
                    email.get("body")
                    or email.get("snippet")
                    or "No readable email content available."
                )

    # Get selected emails
    selected_emails = [
        email
        for email in st.session_state.emails
        if st.session_state.get(
            f"select_{email['id']}", False
        )
    ]

    selected_ids = [
        email["id"] for email in selected_emails
    ]

    st.divider()

    st.subheader("🤖 Email Analysis")

    st.write(
        f"Selected emails: **{len(selected_emails)}**"
    )

    # -----------------------------------------
    # ANALYSE SELECTED EMAILS
    # -----------------------------------------

    if st.button(
        "🚀 Analyse Selected Emails",
        disabled=len(selected_emails) == 0
    ):

        try:
            with st.spinner(
                "Gemini is analysing your selected emails. "
                "This may take a little while..."
            ):

                # Generate individual and consolidated analysis
                report_data = analyze_selected_emails(
                    selected_emails
                )

                # Create temporary PDF file
                temp_file = tempfile.NamedTemporaryFile(
                    suffix=".pdf",
                    delete=False
                )

                pdf_path = temp_file.name
                temp_file.close()

                try:
                    generate_pdf_report(
                        report_data,
                        pdf_path
                    )

                    with open(pdf_path, "rb") as file:
                        pdf_bytes = file.read()

                finally:
                    if os.path.exists(pdf_path):
                        os.remove(pdf_path)

                # Store generated report
                st.session_state.pdf_report = pdf_bytes

                st.session_state.report_selection_ids = (
                    selected_ids.copy()
                )

            st.success(
                "Your detailed email analysis report is ready!"
            )

        except Exception as e:
            st.session_state.pdf_report = None
            st.error(f"Analysis failed: {e}")

    # -----------------------------------------
    # DOWNLOAD PDF
    # -----------------------------------------

    if (
        st.session_state.pdf_report
        and st.session_state.report_selection_ids == selected_ids
    ):

        st.divider()

        st.subheader("📄 Your Analysis Report")

        st.write(
            "Your PDF contains individual email analyses "
            "and a consolidated analysis of all selected emails."
        )

        file_name = (
            "MailMate_AI_Report_"
            + datetime.now().strftime("%Y%m%d_%H%M%S")
            + ".pdf"
        )

        st.download_button(
            label="⬇️ Download PDF Report",
            data=st.session_state.pdf_report,
            file_name=file_name,
            mime="application/pdf"
        )

else:

    st.info(
        "Your emails will appear here after you connect Gmail."
    )
