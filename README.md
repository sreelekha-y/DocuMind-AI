# 📄 DocuMind AI – Your Personal AI Document Manager

**Upload, Understand, Organize and Track Your Important Documents with AI Assistance.**

## 🌟 Overview

DocuMind AI is an AI-powered personal document management application designed to help users securely organize, understand and manage their important PDF documents.

It uses Artificial Intelligence to extract document information, generate simple summaries, answer questions about uploaded documents and track certificate expiry dates with reminder notifications.

## 🎯 Problem Statement

Managing important documents manually can be difficult. People may struggle to find specific information, remember certificate expiry dates and keep their documents organized.

DocuMind AI addresses these challenges through AI-powered document understanding, centralized document management and expiry reminders.

## ✨ Key Features

- **PDF Upload:** Upload and manage multiple PDF documents.
- **AI Document Summary:** Generate clear and simple summaries using Gemini AI.
- **Document Categorization:** Organize documents into categories such as Resume, Certificate, Invoice, Identity Document and Educational Document.
- **Information Extraction:** Extract important details from certificates, including recipient name, course, issuing organization, certificate ID and dates.
- **Ask Your Documents:** Ask questions about uploaded documents and receive AI-generated answers.
- **Certificate Expiry Tracker:** Monitor certificate expiry dates and identify expired, expiring-soon and non-expiring certificates.
- **Reminder Center:** View certificates that require attention.
- **Email Reminders:** Send email notifications for certificates approaching expiry or already expired.
- **Search and Filter:** Find documents by name and category.
- **Dashboard:** View document statistics and category distribution.
- **Document Management:** View and delete uploaded documents.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application interface |
| Google Gemini API | AI summaries and question answering |
| Google Gen AI SDK | Gemini integration |
| SQLite | Database management |
| PyMuPDF | PDF text extraction |
| Tesseract OCR | Text recognition from scanned documents |
| Pillow | Image processing |
| Python-dotenv | Environment variable management |
| SMTP | Email notifications |

## 🧠 AI Tools and Libraries

- Google Gemini API
- Google Gen AI Python SDK
- ChatGPT – Development assistance and debugging

## ⚙️ Application Workflow

1. User logs in to DocuMind AI.
2. User uploads PDF documents.
3. The application extracts document text.
4. Gemini AI analyzes the extracted content.
5. The application generates summaries and extracts important information.
6. Users can ask questions about their documents.
7. Certificate expiry dates are tracked.
8. Users can view in-app reminders and send email notifications.

## 🚀 Installation and Execution

### Prerequisites

- Python installed on your system.
- Git installed.
- Google Gemini API key.
- Tesseract OCR installed if OCR functionality is required.

### Step 1: Clone the Repository

```bash
git clone https://github.com/sreelekha-y/DocuMind-AI.git
```

### Step 2: Open the Project Folder

```bash
cd DocuMind-AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project folder and add your configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
SENDER_EMAIL=your_email_address
SENDER_PASSWORD=your_gmail_app_password
```

**Important:** Never share or upload your API keys, email passwords or `.env` file to GitHub.

### Step 7: Run the Application

```bash
streamlit run app.py
```

The application will open in your web browser.

## 📊 Project Highlights

DocuMind AI combines AI-powered document understanding with practical document management features.

It helps users:
- Save time when reviewing documents.
- Find important information quickly.
- Understand document contents through AI.
- Keep track of certificate expiry dates.
- Receive email alerts for important expiry dates.

## 🔮 Future Enhancements

- Automatic scheduled email notifications.
- Support for additional document formats.
- Improved document security and encryption.
- Advanced document analytics.
- Cloud-based document storage.

## 👩‍💻 Developer

**Y. Sreelekha**

B.Tech – Computer Science and Engineering

GitHub: https://github.com/sreelekha-y

LinkedIn: https://www.linkedin.com/in/yanamala-sreelekha/

---

**DocuMind AI – Making Document Management Smarter with AI.** 📄🤖