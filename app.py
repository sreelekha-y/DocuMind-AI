from types import SimpleNamespace
import streamlit as st
import fitz
import sqlite3
import io
import pytesseract
from PIL import Image
from google import genai
from dotenv import load_dotenv
import os
import json
from datetime import datetime, date
import hashlib
import secrets
import smtplib
from email.message import EmailMessage

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📄",
    layout="wide"
)


# ---------------- DOCUMIND AI VISUAL THEME ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

:root {
    --dm-ink: #172554;
    --dm-muted: #64748b;
    --dm-purple: #6d5ce8;
    --dm-blue: #3478f6;
    --dm-cyan: #14b8a6;
    --dm-border: #e4e9f5;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
      radial-gradient(ellipse at 5% 0%, rgba(109,92,232,.12), transparent 34%),
      radial-gradient(ellipse at 95% 5%, rgba(20,184,166,.10), transparent 30%),
      linear-gradient(180deg, #f7f8ff 0%, #f8fbff 52%, #f4f7fc 100%);
    color: var(--dm-ink);
}

.block-container {
    max-width: 1440px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: #172554 !important;
    letter-spacing: -.035em;
}

h1 {
    font-weight: 800 !important;
    background: linear-gradient(100deg, #4338ca 0%, #6d5ce8 48%, #0891b2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    padding-bottom: .15rem;
}

h2, h3 {
    font-weight: 750 !important;
}

p, label, .stMarkdown, .stText {
    color: #334155;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #ffffff 0%, #f4f6ff 100%);
    border: 1px solid #e2e8f8;
    border-radius: 18px;
    padding: 18px 20px;
    box-shadow: 0 8px 24px rgba(44, 62, 120, .07);
}

[data-testid="stMetricLabel"] {
    color: #64748b !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #4338ca !important;
    font-weight: 800;
}

.stButton > button, .stDownloadButton > button, button[kind="primary"] {
    border: 0 !important;
    border-radius: 12px !important;
    color: white !important;
    background: linear-gradient(100deg, #5b55df 0%, #3478f6 55%, #0891b2 100%) !important;
    font-weight: 700 !important;
    padding: .58rem 1.15rem !important;
    box-shadow: 0 7px 16px rgba(76, 91, 220, .18);
    transition: transform .15s ease, box-shadow .15s ease;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 22px rgba(76, 91, 220, .25);
}

.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
    border-radius: 11px !important;
    border-color: #dbe3f3 !important;
    background: rgba(255,255,255,.92) !important;
}

[data-testid="stFileUploader"] {
    background: linear-gradient(135deg, rgba(238,242,255,.9), rgba(236,253,250,.9));
    border: 1.5px dashed #9aa8ed;
    border-radius: 18px;
    padding: 12px;
}

[data-testid="stExpander"] {
    background: rgba(255,255,255,.88);
    border: 1px solid var(--dm-border);
    border-radius: 14px;
    box-shadow: 0 5px 18px rgba(44, 62, 120, .045);
    overflow: hidden;
}

[data-testid="stTabs"] button {
    border-radius: 10px 10px 0 0;
    font-weight: 700;
}

[data-testid="stAlert"] {
    border-radius: 13px;
}

.dm-hero {
    margin: .7rem 0 1.35rem 0;
    padding: 1.55rem 1.7rem;
    border: 1px solid rgba(109,92,232,.16);
    border-radius: 22px;
    background: linear-gradient(112deg, rgba(238,242,255,.96), rgba(236,254,255,.94) 58%, rgba(240,253,250,.96));
    box-shadow: 0 12px 30px rgba(67,56,202,.07);
}
.dm-hero-kicker {
    color: #6254cf;
    font-size: .72rem;
    font-weight: 800;
    letter-spacing: .13em;
    margin-bottom: .45rem;
}
.dm-hero-title {
    color: #172554;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1.35rem, 2.5vw, 2rem);
    font-weight: 800;
    line-height: 1.2;
}
.dm-hero-title span {
    color: #635bdb;
}
.dm-hero-copy {
    color: #64748b;
    margin-top: .55rem;
    font-size: .96rem;
}
[data-testid="stMetric"] {
    min-height: 112px;
}
[data-testid="stMetricLabel"] p {
    font-size: .88rem;
}
[data-testid="stMetricValue"] div {
    font-size: 1.85rem;
}
hr {
    border-color: #e3e9f5 !important;
}

[data-testid="stHeader"] {
    background: rgba(248,250,255,.72);
}

footer {visibility: hidden;}
#MainMenu {visibility: hidden;}

@media (max-width: 768px) {
    .block-container {
        padding: 1rem .8rem 2rem .8rem;
    }
    h1 { font-size: 1.8rem !important; }
}
</style>
""", unsafe_allow_html=True)
# ----------------------------------------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)




def create_database():
    conn = sqlite3.connect("documind.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)

    # Create documents table if it does not exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            document_name TEXT,
            category TEXT,
            extracted_text TEXT,
            upload_date TEXT,
            UNIQUE(user_id, document_name)
        )
    """)

    # Add notification email support to existing and new user accounts.
    cursor.execute("PRAGMA table_info(users)")
    user_columns = [column[1] for column in cursor.fetchall()]
    if "notification_email" not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN notification_email TEXT DEFAULT ''")

    # Record sent reminders so the same certificate alert is not emailed repeatedly.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS email_reminder_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            document_name TEXT NOT NULL,
            expiry_date TEXT NOT NULL,
            reminder_status TEXT NOT NULL,
            sent_at TEXT NOT NULL,
            UNIQUE(user_id, document_name, expiry_date, reminder_status)
        )
    """)

    # Check existing columns
    cursor.execute("PRAGMA table_info(documents)")
    columns = [column[1] for column in cursor.fetchall()]

    if "user_id" not in columns:
        cursor.execute("""
            ALTER TABLE documents
            ADD COLUMN user_id INTEGER
        """)

    # Check whether document_name has an old global UNIQUE restriction
    cursor.execute("PRAGMA index_list(documents)")
    indexes = cursor.fetchall()

    old_unique_constraint = False

    for index in indexes:
        if index[2] == 1:
            index_name = index[1]
            cursor.execute(f'PRAGMA index_info("{index_name}")')
            index_columns = [row[2] for row in cursor.fetchall()]

            if index_columns == ["document_name"]:
                old_unique_constraint = True

    # Rebuild the old table with user-specific uniqueness
    if old_unique_constraint:
        cursor.execute("""
            ALTER TABLE documents RENAME TO documents_old
        """)

        cursor.execute("""
            CREATE TABLE documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                document_name TEXT,
                category TEXT,
                extracted_text TEXT,
                upload_date TEXT,
                UNIQUE(user_id, document_name)
            )
        """)

        cursor.execute("""
            INSERT INTO documents
            (id, user_id, document_name, category, extracted_text, upload_date)
            SELECT id, user_id, document_name, category, extracted_text, upload_date
            FROM documents_old
        """)

        cursor.execute("DROP TABLE documents_old")

    conn.commit()
    conn.close()


create_database()




def save_document(user_id, document_name, category, extracted_text):
    conn = sqlite3.connect("documind.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO documents
        (user_id, document_name, category, extracted_text, upload_date)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(user_id, document_name)
        DO UPDATE SET
            category = excluded.category,
            extracted_text = excluded.extracted_text,
            upload_date = excluded.upload_date
    """, (
        user_id,
        document_name,
        category,
        extracted_text,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_notification_email(user_id):
    conn = sqlite3.connect("documind.db")
    cursor = conn.cursor()
    cursor.execute("SELECT notification_email FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row and row[0] else ""


def save_notification_email(user_id, email):
    conn = sqlite3.connect("documind.db")
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET notification_email = ? WHERE id = ?",
        (email.strip(), user_id)
    )
    conn.commit()
    conn.close()


def send_expiry_email(recipient, records, user_id):
    sender = os.getenv("SENDER_EMAIL", "").strip()
    app_password = os.getenv("SENDER_PASSWORD", "").replace(" ", "").strip()

    if not sender or not app_password:
        return False, "Add SENDER_EMAIL and SENDER_PASSWORD to your private .env file."

    pending = []
    conn = sqlite3.connect("documind.db")
    cursor = conn.cursor()

    for record in records:
        status, days_left = calculate_expiry(record["expiry_date"])
        if status not in ("Expired", "Expiring Soon"):
            continue

        cursor.execute("""
            SELECT 1 FROM email_reminder_log
            WHERE user_id = ? AND document_name = ? AND expiry_date = ? AND reminder_status = ?
        """, (user_id, record["document_name"], record["expiry_date"], status))
        if cursor.fetchone() is None:
            pending.append((record, status, days_left))

    if not pending:
        conn.close()
        return True, "No new expiry alerts to email. Previously sent alerts will not be duplicated."

    message = EmailMessage()
    message["Subject"] = f"DocuMind AI: {len(pending)} certificate expiry reminder(s)"
    message["From"] = sender
    message["To"] = recipient
    lines = [
        "Hello,",
        "",
        "DocuMind AI found certificate(s) that need your attention:",
        ""
    ]
    for record, status, days_left in pending:
        if status == "Expired":
            detail = f"Expired {abs(days_left)} day(s) ago"
        else:
            detail = f"Expires in {days_left} day(s)"
        lines.append(f"- {record['document_name']}: {detail} (expiry date: {record['expiry_date']})")
    lines.extend(["", "Open DocuMind AI to review your documents.", "", "This is an automated reminder from DocuMind AI."])
    message.set_content("\n".join(lines))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
            server.starttls()
            server.login(sender, app_password)
            server.send_message(message)

        sent_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for record, status, days_left in pending:
            cursor.execute("""
                INSERT OR IGNORE INTO email_reminder_log
                (user_id, document_name, expiry_date, reminder_status, sent_at)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, record["document_name"], record["expiry_date"], status, sent_at))
        conn.commit()
        conn.close()
        return True, f"Email reminder sent to {recipient}."
    except Exception as error:
        conn.close()
        return False, f"Email could not be sent: {error}"


def send_test_email(recipient):
    sender = os.getenv("SENDER_EMAIL", "").strip()
    app_password = os.getenv("SENDER_PASSWORD", "").replace(" ", "").strip()
    if not sender or not app_password:
        return False, "Add SENDER_EMAIL and SENDER_PASSWORD to your private .env file."

    message = EmailMessage()
    message["Subject"] = "DocuMind AI email test"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        "Hello! This is a test email from DocuMind AI. "
        "Your email reminder connection is working."
    )
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
            server.starttls()
            server.login(sender, app_password)
            server.send_message(message)
        return True, f"Test email sent to {recipient}."
    except Exception as error:
        return False, f"Test email failed: {error}"


def register_user(username, password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    conn = sqlite3.connect("documind.db")
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO users (username, password_hash, salt)
            VALUES (?, ?, ?)
        """, (username, password_hash, salt))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def login_user(username, password):
    conn = sqlite3.connect("documind.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, password_hash, salt
        FROM users
        WHERE username = ?
    """, (username,))

    user = cursor.fetchone()
    conn.close()

    if user is None:
        return None

    user_id, stored_hash, salt = user

    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    if secrets.compare_digest(entered_hash, stored_hash):
        return user_id

    return None


# Initialize login session
if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = None


# Show login screen if user is not logged in
if st.session_state.user_id is None:

    st.title("📄 DocuMind AI")
    st.subheader("Your Personal AI Document Manager")


    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        st.subheader("Welcome Back!")

        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")

            login_button = st.form_submit_button("Login")

            if login_button:
                user_id = login_user(username, password)

                if user_id is not None:
                    st.session_state.user_id = user_id
                    st.session_state.username = username
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

    with register_tab:
        st.subheader("Create Your Account")

        with st.form("register_form"):
            new_username = st.text_input("Choose Username")
            new_password = st.text_input("Create Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")

            register_button = st.form_submit_button("Register")

            if register_button:
                if not new_username.strip() or not new_password:
                    st.warning("Please fill in all fields.")

                elif new_password != confirm_password:
                    st.error("Passwords do not match.")

                elif len(new_password) < 8:
                    st.warning("Password must contain at least 8 characters.")

                else:
                    success = register_user(
                        new_username.strip(),
                        new_password
                    )

                    if success:
                        st.success("Account created! Please log in.")
                    else:
                        st.error("Username already exists.")

    st.stop()

st.title("📄 DocuMind AI")
st.subheader("Your Personal AI Document Manager")

st.markdown("""
<div class="dm-hero">
  <div class="dm-hero-kicker">YOUR PERSONAL WORKSPACE</div>
  <div class="dm-hero-title">All your important documents, <span>in one place.</span></div>
  <div class="dm-hero-copy">Upload, understand, organize and keep track of your documents with AI assistance.</div>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([5, 1])

with col2:
    if st.button("🚪 Logout"):
        st.session_state.user_id = None
        st.session_state.username = None
        st.session_state.edited_certificates = {}
        st.session_state.deleted_documents = []
        st.rerun()

st.write("Upload, organize and manage your important documents.")

st.divider()

st.header("📤 Upload Your Documents")

uploaded_files = st.file_uploader(
    "Choose your PDF documents",
    type=["pdf"],
    accept_multiple_files=True
)




def extract_pdf_text(pdf_file):
    doc = fitz.open(stream=pdf_file, filetype="pdf")

    extracted_text = ""

    # First, try normal PDF text extraction
    for page in doc:
        extracted_text += page.get_text()

    # If no readable text is found, use OCR
    if not extracted_text.strip():
        extracted_text = ""

        for page in doc:
            pix = page.get_pixmap(matrix=fitz.Matrix(3, 3))

            image = Image.open(io.BytesIO(pix.tobytes("png")))

            # Improve image quality for OCR
            image = image.convert("L")

            extracted_text += pytesseract.image_to_string(
                image,
                config="--psm 6"
            )
         

    doc.close()

    return extracted_text

def categorize_document(text):

    text = text.lower()

    if any(word in text for word in ["marksheet", "semester", "sgpa", "laboratory", "practical record", "roll number", "academic year"]):
        return "Educational Document"

    elif "resume" in text or "career objective" in text:
        return "Resume"

    elif "invoice" in text or "total amount" in text:
        return "Invoice"

    elif "certificate" in text or "certified" in text:
        return "Certificate"

    elif "passport" in text or "identity" in text:
        return "Identity Document"

    else:
        return "Other Document"

def generate_summary(text):

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Summarize this document in simple and clear bullet points:\n\n{text}"
    )

    return response.text




def extract_certificate_details(text):

    prompt = f"""
    Extract the following information from this certificate:

    1. Recipient Name
    2. Course Name
    3. Issuing Organization
    4. Certificate ID
    5. Issue Date
    6. Expiry Date

    If information is unavailable, write "Not mentioned".
    If there is no expiry date, write "No expiry".

    Return only a valid JSON object with these exact keys:
    recipient_name, course_name, issuing_organization,
    certificate_id, issue_date, expiry_date.

    Do not include explanations before or after the JSON.

    Certificate Text:
    {text}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()

    result = result.replace("```json", "")
    result = result.replace("```", "")
    result = result.strip()

    start = result.find("{")
    end = result.rfind("}") + 1

    if start == -1 or end == 0:
        raise ValueError("Gemini did not return valid JSON.")

    result = result[start:end]

    return json.loads(result)



def calculate_expiry(expiry_date):

    if expiry_date == "No expiry":
        return "No expiry", None

    if expiry_date == "Not mentioned":
        return "Unknown", None

    try:
        expiry = datetime.strptime(
            expiry_date,
            "%d %B %Y"
        ).date()

        today = date.today()

        remaining_days = (expiry - today).days

        if remaining_days < 0:
            return "Expired", remaining_days

        elif remaining_days <= 30:
            return "Expiring Soon", remaining_days

        else:
            return "Valid", remaining_days

    except ValueError:
        return "Invalid Date Format", None



if "deleted_documents" not in st.session_state:
    st.session_state.deleted_documents = []

user_folder = os.path.join("uploaded_documents", f"user_{st.session_state.user_id}")
os.makedirs(user_folder, exist_ok=True)

documents = {}
certificate_records = []
edit_file = f"certificate_edits_user_{st.session_state.user_id}.json"
if "edited_certificates" not in st.session_state:

    if os.path.exists(edit_file):

        with open(edit_file, "r", encoding="utf-8") as f:
            st.session_state.edited_certificates = json.load(f)

    else:
        st.session_state.edited_certificates = {}

search_query = st.text_input(
    "🔍 Search your uploaded documents",
    placeholder="Enter document name..."
)

files_to_process = []

# Add newly uploaded PDFs
for uploaded_file in uploaded_files or []:
    files_to_process.append(uploaded_file)

# Load previously saved PDFs
os.makedirs(user_folder, exist_ok=True)


for filename in os.listdir(user_folder):

    if filename.lower().endswith(".pdf"):

        if filename not in [f.name for f in files_to_process]:

            file_path = os.path.join(user_folder, filename)

            with open(file_path, "rb") as f:
                pdf_data = f.read()

            files_to_process.append(
                SimpleNamespace(
                    name=filename,
                    getvalue=lambda data=pdf_data: data
                )
            )

if files_to_process:
    st.info(f"📂 {len(files_to_process)} document(s) available.")
    for file in files_to_process:
        os.makedirs(user_folder, exist_ok=True)
        file_path = os.path.join(user_folder, file.name)

        with open(file_path, "wb") as f:
            f.write(file.getvalue())

        st.success(f"Uploaded: {file.name}")

        extracted_text = extract_pdf_text(file.getvalue())

        if file.name in st.session_state.deleted_documents:
            continue

        if extracted_text.strip():

            documents[file.name] = extracted_text

            with st.expander("🔍 Debug: Check Extracted Text"):
                st.text(extracted_text)

            category = categorize_document(extracted_text)

            save_document(
                st.session_state.user_id,
                file.name,
                category,
                extracted_text
            )
            

            st.subheader("Document Information")

            st.write("**Document Name:**", file.name)

            st.write("**Category:**", category)

            st.subheader("🤖 AI Document Summary")

            with st.spinner("Gemini AI is summarizing your document..."):

                try:
                    summary = generate_summary(extracted_text)
                    st.write(summary)
                    st.download_button(
                        label="📥 Download Summary",
                        data=summary,
                        file_name=f"{file.name}_summary.txt",
                        mime="text/plain",
                        key=f"summary_{file.name}"
                    )

                except Exception as e:
                    st.error(f"Unable to generate summary: {e}")

                    
           
            if category == "Certificate":

                st.subheader("📋 Extracted Certificate Details")

                with st.spinner("Gemini is extracting certificate details..."):

                    try:
                        certificate_details = extract_certificate_details(extracted_text)

                        if file.name in st.session_state.edited_certificates:
                            certificate_details = st.session_state.edited_certificates[file.name].copy()

                        certificate_records.append({
                            "document_name": file.name,
                            "recipient_name": certificate_details.get("recipient_name", "Not mentioned"),
                            "course_name": certificate_details.get("course_name", "Not mentioned"),
                            "expiry_date": certificate_details.get("expiry_date", "Not mentioned")
                        })

                        st.write("**Recipient Name:**", certificate_details.get("recipient_name", "Not mentioned"))
                        st.write("**Course Name:**", certificate_details.get("course_name", "Not mentioned"))
                        st.write("**Issuing Organization:**", certificate_details.get("issuing_organization", "Not mentioned"))
                        st.write("**Certificate ID:**", certificate_details.get("certificate_id", "Not mentioned"))
                        st.write("**Issue Date:**", certificate_details.get("issue_date", "Not mentioned"))

                        expiry_date = certificate_details.get("expiry_date", "Not mentioned")

                        st.write("**Expiry Date:**", expiry_date)

                        with st.expander("✏️ Edit Certificate Details"):

                            edited_recipient = st.text_input(
                                "Recipient Name",
                                value=certificate_details.get("recipient_name", "Not mentioned"),
                                key=f"recipient_{file.name}"
                            )

                            edited_course = st.text_input(
                                "Course Name",
                                value=certificate_details.get("course_name", "Not mentioned"),
                                key=f"course_{file.name}"
                            )

                            edited_expiry = st.text_input(
                                "Expiry Date",
                                value=expiry_date,
                                key=f"expiry_{file.name}"
                            )

                            if st.button("💾 Save Changes", key=f"save_{file.name}"):

                                certificate_details["recipient_name"] = edited_recipient
                                certificate_details["course_name"] = edited_course
                                certificate_details["expiry_date"] = edited_expiry

                                st.session_state.edited_certificates[file.name] = certificate_details.copy()
                                with open(edit_file, "w", encoding="utf-8") as f:
                                    json.dump(st.session_state.edited_certificates, f, indent=4)
                                for record in certificate_records:
                                    if record["document_name"] == file.name:
                                        record["recipient_name"] = edited_recipient
                                        record["course_name"] = edited_course
                                        record["expiry_date"] = edited_expiry

                                st.success("Certificate details updated successfully!")
                                

                        status, remaining_days = calculate_expiry(expiry_date)

                        st.subheader("⏰ Certificate Expiry Status")

                        if status == "No expiry":
                            st.success("This certificate has no expiry date.")

                        elif status == "Expired":
                            st.error(f"This certificate expired {abs(remaining_days)} days ago.")

                        elif status == "Expiring Soon":
                            st.warning(f"This certificate expires in {remaining_days} days.")

                        elif status == "Valid":
                            st.success(f"This certificate is valid. {remaining_days} days remaining.")

                        else:
                            st.info(f"Expiry status: {status}")

                    except Exception as e:
                        st.error(f"Unable to extract certificate details: {e}")



            with st.expander(f"View content: {file.name}"):
                st.text(extracted_text)

            st.download_button(
                label="📥 Download Original PDF",
                data=file.getvalue(),
                file_name=file.name,
                mime="application/pdf",
                key=f"original_{file.name}"
            )

        else:
            st.warning("No readable text found in this PDF.")

    if documents:


        total_documents = len(documents)

        resume_count = 0
        certificate_count = 0
        educational_count = 0

        expired_count = 0
        expiring_soon_count = 0
        valid_count = 0
        no_expiry_count = 0

        for document_text in documents.values():

            category = categorize_document(document_text)

            if category == "Resume":
                resume_count += 1

            elif category == "Certificate":
                certificate_count += 1

            elif category == "Educational Document":
                educational_count += 1

        for record in certificate_records:

            status, remaining_days = calculate_expiry(record["expiry_date"])

            if status == "Expired":
                expired_count += 1

            elif status == "Expiring Soon":
                expiring_soon_count += 1

            elif status == "Valid":
                valid_count += 1

            elif status == "No expiry":
                no_expiry_count += 1

        st.subheader("📊 Document Dashboard")
        st.divider()
        st.header("⏰ Certificate Expiry Tracker")

        if certificate_records:

            for record in certificate_records:

                st.write("📄", record["document_name"])
                st.write("**Recipient:**", record["recipient_name"])
                st.write("**Course:**", record["course_name"])
                st.write("**Expiry Date:**", record["expiry_date"])

                status, remaining_days = calculate_expiry(record["expiry_date"])

                if status == "Expired":
                    st.error(f"Expired {abs(remaining_days)} days ago")

                elif status == "Expiring Soon":
                    st.warning(f"Expires in {remaining_days} days")

                elif status == "Valid":
                    st.success(f"Valid - {remaining_days} days remaining")

                elif status == "No expiry":
                    st.info("This certificate has no expiry date")

                else:
                    st.info(f"Status: {status}")

                st.divider()

        else:
            st.info("No certificate details available yet.")
                

        # In-app certificate reminder center
        st.divider()
        st.subheader("🔔 Certificate Reminder Center")
        st.caption("Review certificates that have expired or are approaching their expiry date.")

        expired_reminders = []
        upcoming_reminders = []

        for record in certificate_records:
            reminder_status, days_left = calculate_expiry(record["expiry_date"])

            if reminder_status == "Expired":
                expired_reminders.append((record, days_left))
            elif reminder_status == "Expiring Soon":
                upcoming_reminders.append((record, days_left))

        reminder_col1, reminder_col2 = st.columns(2)

        with reminder_col1:
            st.markdown("#### 🚨 Expired certificates")
            if expired_reminders:
                for record, days_left in expired_reminders:
                    st.error(
                        f'**{record["document_name"]}** — expired {abs(days_left)} day(s) ago.'
                    )
            else:
                st.success("No expired certificates.")

        with reminder_col2:
            st.markdown("#### ⏳ Expiring within 30 days")
            if upcoming_reminders:
                for record, days_left in upcoming_reminders:
                    st.warning(
                        f'**{record["document_name"]}** — expires in {days_left} day(s).'
                    )
            else:
                st.success("No certificates expiring within 30 days.")

        st.caption("In-app reminders are displayed here whenever certificates are expired or approaching their expiry date. Email reminders can be sent using the Email Reminder Settings.")

        # Email reminder settings for the currently logged-in user.
        st.subheader("📧 Email Reminder Settings")
        saved_email = get_notification_email(st.session_state.user_id)
        with st.form("email_reminder_settings"):
            notification_email = st.text_input(
                "Where should DocuMind AI send expiry reminders?",
                value=saved_email,
                placeholder="yourname@example.com"
            )
            save_email_button = st.form_submit_button("Save notification email")
            if save_email_button:
                if notification_email.strip() and "@" not in notification_email:
                    st.error("Please enter a valid email address.")
                else:
                    save_notification_email(st.session_state.user_id, notification_email)
                    st.success("Notification email saved.")
                    st.rerun()

        sender_configured = bool(
            os.getenv("SENDER_EMAIL", "").strip()
            and os.getenv("SENDER_PASSWORD", "").strip()
        )
        if saved_email and sender_configured:
            test_col, reminder_col = st.columns(2)
            if test_col.button("✉️ Send test email"):
                with st.spinner("Sending test email..."):
                    test_ok, test_message = send_test_email(saved_email)
                if test_ok:
                    st.success(test_message)
                else:
                    st.error(test_message)

            if reminder_col.button("📨 Check and send pending reminders"):
                with st.spinner("Checking certificate expiry reminders..."):
                    email_ok, email_message = send_expiry_email(
                        saved_email, certificate_records, st.session_state.user_id
                    )
                if email_ok:
                    st.success(email_message)
                else:
                    st.error(email_message)
        elif not sender_configured:
            st.info("To enable email delivery, add SENDER_EMAIL and SENDER_PASSWORD to your private .env file, then restart the app.")
        elif not saved_email:
            st.info("Save your notification email address to enable email reminders.")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Documents", total_documents)
        col2.metric("Resumes", resume_count)
        col3.metric("Certificates", certificate_count)
        col4.metric("Educational Documents", educational_count)

        st.divider()
        st.subheader("📊 Document Category Distribution")

        category_data = {
            "Resume": resume_count,
            "Certificate": certificate_count,
            "Educational Document": educational_count,
            "Other Document": total_documents - resume_count - certificate_count - educational_count
        }

        st.bar_chart(category_data)

        st.divider()
        st.subheader("📅 Certificate Expiry Overview")

        col5, col6, col7, col8 = st.columns(4)

        col5.metric("Expired", expired_count)
        col6.metric("Expiring Soon", expiring_soon_count)
        col7.metric("Valid", valid_count)
        col8.metric("No Expiry", no_expiry_count)
      
        
        st.divider()

        st.subheader("📁 Your Documents")

        categories = ["All", "Resume", "Certificate", "Educational Document", "Invoice", "Identity Document", "Other Document"]

        selected_category = st.selectbox(
            "Filter documents by category:",
            categories
        )

        filtered_documents = {
            name: text
            for name, text in documents.items()
            if search_query.lower() in name.lower()
            and (
                selected_category == "All"
                or categorize_document(text) == selected_category
            )
        }

        if st.session_state.get("delete_success", False):
            st.success("Document deleted successfully!")
            st.session_state.delete_success = False

        if filtered_documents:

            for name in filtered_documents:

                col1, col2 = st.columns([4, 1])

                col1.write("📄 " + name)

                if col2.button("🗑️ Delete", key=f"delete_{name}"):

                    # Delete PDF
                    file_path = os.path.join(user_folder, name)

                    if os.path.exists(file_path):
                        os.remove(file_path)

                    # Delete edited certificate details
                    if os.path.exists(edit_file):
                        with open(edit_file, "r", encoding="utf-8") as f:
                            edited_data = json.load(f)
                    else:
                        edited_data = {}

                    if name in edited_data:
                        del edited_data[name]

                    with open(edit_file, "w", encoding="utf-8") as f:
                        json.dump(edited_data, f, indent=4)

                    # Update Streamlit session
                    st.session_state.edited_certificates = edited_data

                    if name not in st.session_state.deleted_documents:
                        st.session_state.deleted_documents.append(name)

                    st.session_state.delete_success = True

                    st.rerun()

        else:
            st.warning("No matching documents found.")


        st.divider()

        st.header("💬 Ask Your Documents")

        selected_document = st.selectbox(
            "Select a document",
            list(documents.keys())
        )

        question = st.text_input(
            "Ask a question about your document:"
        )

        if st.button("Get Answer"):

            if question.strip():

                prompt = f"""
                You are DocuMind AI, an intelligent document assistant.

                Answer the user's question using only the information
                available in the provided document.

                Instructions:
                1. Give accurate and clear answers.
                2. Do not invent or assume information.
                3. If the information is missing or unreadable in the extracted text, clearly say:
                "The information could not be identified clearly from the uploaded document."
                4. Never guess numbers, names, or dates.
                5. If the text is unclear, explain which information is unclear.

                Document:
                {documents[selected_document]}

                Question:
                {question}

                Answer:
                """

                with st.spinner("Gemini is finding your answer..."):

                    try:
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )

                        st.subheader("🤖 Answer")
                        st.write(response.text)

                    except Exception as e:
                        st.error(f"Unable to answer: {e}")

            else:
                st.warning("Please enter a question.")

    else:
        st.info("No readable text found in the uploaded PDFs.")

else:
    st.info("Please upload a PDF to get started.")


