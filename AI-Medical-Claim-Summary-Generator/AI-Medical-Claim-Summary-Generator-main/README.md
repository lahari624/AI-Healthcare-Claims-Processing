# 🏥 AI Medical Claim Summary Generator

<div align="center">

### AI-Powered Medical Document Analysis using OCR & Groq LLM

Analyze hospital bills, prescriptions, lab reports, and discharge summaries using Artificial Intelligence to generate structured medical claim summaries in seconds.

<p>

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.116-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/TailwindCSS-38BDF8?style=for-the-badge&logo=tailwind-css&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM-F55036?style=for-the-badge)
![PaddleOCR](https://img.shields.io/badge/PaddleOCR-OCR-blue?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

</p>

</div>

---

# 📖 Overview

AI Medical Claim Summary Generator is an AI-powered web application that simplifies the analysis of medical claim documents.

Instead of manually reviewing hospital bills, prescriptions, discharge summaries, and laboratory reports, users simply upload their documents and receive an organized medical claim summary generated using OCR and Large Language Models.

The application combines OCR technology with the Groq API to automatically extract structured information from multiple medical documents and generate a professional claim report suitable for review.

This project demonstrates how Artificial Intelligence can automate medical document processing while reducing manual effort and improving consistency.

---

# ✨ Key Features

## 📄 Document Upload

- Upload multiple medical documents
- Support for PDF and Images
- Drag & Drop interface
- Multiple document categories

Supported document types:

- Hospital Bills
- Prescriptions
- Laboratory Reports
- Discharge Summaries

---

## 🔍 OCR Processing

Uses PaddleOCR as the primary OCR engine with automatic Tesseract fallback.

Features include:

- High accuracy text extraction
- OCR confidence scores
- Automatic fallback mechanism
- Multi-page PDF support
- Image preprocessing
- Background OCR processing

---

## 🤖 AI Analysis

Powered by Groq LLM.

The AI automatically extracts:

- Patient Information
- Hospital Details
- Doctor Details
- Diagnosis
- Treatment
- Medicines
- Laboratory Tests
- Admission Date
- Discharge Date
- Billing Amount
- Important Medical Notes

---

## 📑 Report Generation

Generate professional reports in multiple formats.

Supported exports:

- PDF
- JSON
- CSV

Reports include:

- Complete patient summary
- Diagnosis
- Treatment
- Medicines
- Hospital information
- Billing details
- AI-generated claim summary

---

## 🔎 Claim Management

- Search processed claims
- Filter by status
- View claim history
- Download reports
- Delete processed claims

---

## ⚡ Background Processing

Medical documents are processed asynchronously.

Workflow:

Upload

↓

OCR

↓

AI Analysis

↓

Database Storage

↓

Report Generation

↓

Ready for Download

---

## 🌐 Open Access

This application does not require:

- Login
- Registration
- User Accounts
- Authentication
- Admin Panel

Anyone can immediately start using the application.

---

# 🚀 Why This Project?

Medical insurance claim processing is traditionally a manual and time-consuming task.

Reviewers often spend significant time reading hospital bills, prescriptions, discharge summaries, and laboratory reports before preparing claim documentation.

This project demonstrates how Artificial Intelligence can automate that workflow by combining:

- OCR
- Large Language Models
- Document Processing
- PDF Generation

into a single application capable of producing structured claim summaries within seconds.

---

# 🛠 Technology Stack

| Category | Technology |
|-----------|------------|
| Backend | FastAPI |
| Language | Python 3.11+ |
| Frontend | React 18 |
| UI | Tailwind CSS |
| Language | TypeScript |
| OCR | PaddleOCR |
| OCR Fallback | Tesseract OCR |
| AI | Groq API |
| Database | SQLite |
| ORM | SQLAlchemy 2.x |
| Validation | Pydantic v2 |
| Reports | ReportLab |
| API Testing | Pytest |
| Containerization | Docker |
| Reverse Proxy | Nginx |

---

# 🏗 System Architecture

```

                User
                  │
                  ▼
        React + TypeScript UI
                  │
                  ▼
            FastAPI Backend
                  │
     ┌────────────┼────────────┐
     ▼            ▼            ▼
 OCR Service   AI Service   Database
(PaddleOCR)     (Groq)      (SQLite)
     │            │            │
     └──────┬─────┴────────────┘
            ▼
      Report Generator
      (PDF / JSON / CSV)

```

---

# 📂 Project Structure

```

claimscan/

├── backend/
│
├── frontend/
│
├── docker/
│
├── tests/
│
├── uploads/
│
├── reports/
│
├── README.md
│
└── LICENSE

```

---

# ⚙️ Installation

## 📋 Prerequisites

Before running the project, ensure the following software is installed:

- Python 3.11+
- Node.js 20+
- npm
- Git
- Docker (Optional)
- Tesseract OCR
- PaddleOCR Dependencies

---

# 🐳 Docker Installation (Recommended)

### 1. Clone Repository

```bash
git clone https://github.com/HuzaifaAIDev/AI-Medical-Claim-Summary-Generator.git

cd AI-Medical-Claim-Summary-Generator
```

---

### 2. Configure Environment Variables

Copy the example environment file.

```bash
cp backend/.env.example backend/.env
```

Open the file and configure your API key.

```env
GROQ_API_KEY=your_api_key_here
```

---

### 3. Build Containers

```bash
docker compose -f docker/docker-compose.yml up --build
```

or

```bash
make up
```

---

### 4. Open the Application

Frontend

```
http://localhost
```

Swagger Documentation

```
http://localhost:8000/api/docs
```

ReDoc Documentation

```
http://localhost:8000/api/redoc
```

---

# 💻 Local Development

## Backend

```bash
cd backend
```

Create Virtual Environment

### Windows

```bash
python -m venv .venv

.venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Copy environment variables

```bash
cp .env.example .env
```

Run the FastAPI server

```bash
uvicorn app.main:app --reload
```

Backend runs on

```
http://localhost:8000
```

---

## Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend runs on

```
http://localhost:5173
```

---

# 🔑 Environment Variables

Example:

```env
GROQ_API_KEY=your_api_key_here

DATABASE_URL=sqlite+aiosqlite:///./claimscan.db

UPLOAD_DIRECTORY=uploads

REPORT_DIRECTORY=reports

MAX_UPLOAD_SIZE=10485760

ALLOWED_FILE_TYPES=pdf,png,jpg,jpeg
```

---

# 📦 Database

This project uses SQLite as the default database.

Advantages:

- Zero configuration
- Lightweight
- Fast
- Perfect for local deployment
- No authentication system required

Database tables are automatically created during application startup.

No Alembic migrations are required.

---

# 🚀 Application Workflow

```
Upload Documents
        │
        ▼
Document Validation
        │
        ▼
OCR Processing
(PaddleOCR)
        │
        ▼
Tesseract Fallback
(If Required)
        │
        ▼
Combine Extracted Text
        │
        ▼
Groq AI Analysis
        │
        ▼
Structured Information
        │
        ▼
Store in SQLite
        │
        ▼
Generate Reports
        │
        ▼
Download PDF / JSON / CSV
```

---

# 📡 API Documentation

Interactive API documentation is available after running the backend.

Swagger UI

```
http://localhost:8000/api/docs
```

ReDoc

```
http://localhost:8000/api/redoc
```

---

# 📋 API Endpoints

## Analyze Medical Documents

```
POST /api/v1/claims/analyze
```

Uploads one or more medical documents and starts background processing.

---

## List Claims

```
GET /api/v1/claims
```

Returns all processed claims.

Supports

- Search
- Pagination
- Status Filter

---

## Claim Details

```
GET /api/v1/claims/{id}
```

Returns complete extracted information.

---

## Delete Claim

```
DELETE /api/v1/claims/{id}
```

Deletes a processed claim.

---

## Export PDF

```
GET /api/v1/claims/{id}/export/pdf
```

---

## Export JSON

```
GET /api/v1/claims/{id}/export/json
```

---

## Export CSV

```
GET /api/v1/claims/{id}/export/csv
```

---

## Download Original Document

```
GET /api/v1/claims/{id}/documents/{document_id}/download
```

---
# 📸 Application Screenshots

## 🏠 Home Page

![Home](screenshots/home.png)

---

## 📤 Upload Documents

![Upload Documents](screenshots/upload-documents.png)

---

## ⏳ Processing

![Processing](screenshots/processing.png)

---

## 🤖 AI Claim Summary

![Claim Summary](screenshots/claim-summary.png)

---

## 📑 Generated PDF Report

![PDF Report](screenshots/pdf-report.png)

---

## 📂 My Claims

![My Claims](screenshots/my-claims.png)

---

## 📚 Swagger API

![Swagger API](screenshots/swagger-api.png)

---

## 🏗️ System Architecture

![Architecture](screenshots/architecture.png)
This demonstrates:

- Upload
- OCR
- AI Processing
- Report Generation
- Export


---

# 🧪 Testing

This project includes an API integration test suite to verify the complete document processing workflow.

Run the tests:

```bash
cd backend

pytest -v
```

The test suite validates:

- ✅ File Upload
- ✅ OCR Pipeline
- ✅ AI Processing
- ✅ Database Operations
- ✅ Search API
- ✅ PDF Export
- ✅ JSON Export
- ✅ CSV Export
- ✅ Delete Claim

Only external OCR models and Groq API requests are mocked. Everything else executes against a real temporary SQLite database.

---

# ⚡ Performance

The application is designed for responsive document processing.

### Optimization Techniques

- Background task processing
- Asynchronous FastAPI endpoints
- Async SQLAlchemy
- SQLite indexing
- OCR confidence filtering
- Single AI request for all uploaded documents
- Efficient PDF generation
- Lightweight React frontend

---

# 🔒 Security

Although this project does not require authentication, several security measures are implemented.

### File Validation

- File type validation
- Maximum upload size
- Invalid file rejection
- Safe file storage

### API Validation

- Request validation using Pydantic
- Input sanitization
- Structured error responses

### AI Safety

- Prompt instructions prevent hallucinated values
- Missing information is returned as empty instead of guessed
- AI extracts only evidence found within uploaded documents

---

# 🧠 AI Processing Pipeline

```

                Upload Documents
                        │
                        ▼
              OCR Text Extraction
                        │
                        ▼
      Merge OCR Results Into One Prompt
                        │
                        ▼
            Send Request To Groq API
                        │
                        ▼
        Structured Medical Information
                        │
                        ▼
         Generate Professional Summary
                        │
                        ▼
             Save Into SQLite Database
                        │
                        ▼
             Generate Export Reports

```

---

# 🔍 OCR Pipeline

```

PDF / Images

        │

        ▼

PaddleOCR

        │

Confidence Check

        │

        ▼

Tesseract Fallback

        │

        ▼

Merged OCR Output

        │

        ▼

Groq AI Processing

```

---

# 💡 Why Groq API?

Groq provides extremely fast inference for modern Large Language Models.

Benefits include:

- High-speed inference
- Low latency
- Excellent structured extraction
- Cost-effective API usage
- Reliable JSON generation
- Production-ready infrastructure

Using one combined AI request enables the model to understand relationships across multiple uploaded documents, improving extraction accuracy compared to analyzing documents independently.

---

# 📂 Detailed Project Structure

```

AI-Medical-Claim-Summary-Generator/

├── backend/
│
│   ├── app/
│   │
│   ├── api/
│   │
│   ├── core/
│   │
│   ├── models/
│   │
│   ├── schemas/
│   │
│   ├── services/
│   │
│   ├── uploads/
│   │
│   ├── reports/
│   │
│   └── tests/
│
├── frontend/
│
│   ├── src/
│   │
│   ├── assets/
│   │
│   ├── pages/
│   │
│   ├── components/
│   │
│   ├── hooks/
│   │
│   ├── lib/
│   │
│   └── styles/
│
├── docker/
│
├── screenshots/
│
├── README.md
│
└── LICENSE

```

---

# 🌟 Key Highlights

✔ AI-Powered Medical Claim Analysis

✔ OCR-based Document Extraction

✔ Groq Large Language Model Integration

✔ Multi-file Upload

✔ PDF Report Generation

✔ JSON Export

✔ CSV Export

✔ Modern React Interface

✔ FastAPI REST API

✔ Background Processing

✔ SQLite Database

✔ Fully Open Access

✔ Docker Support

---

# 📈 Future Roadmap

The following features are planned for future releases.

## Version 1.1

- Multiple OCR language support
- Better PDF formatting
- Improved OCR preprocessing
- Faster document processing

---

## Version 1.2

- Medical Timeline Generation
- Medical Entity Highlighting
- Batch Claim Processing
- AI Confidence Dashboard

---

## Version 2.0

- ICD-10 Code Detection
- CPT Code Extraction
- Fraud Risk Indicators
- Insurance Eligibility Checks
- Medical Claim Analytics Dashboard
- PostgreSQL Support
- Cloud Deployment
- Email Report Sharing

---

# 🌍 Deployment

The application can be deployed using:

- Docker
- Render
- Railway
- Azure
- AWS
- DigitalOcean
- Self-hosted Linux Server

---

# 📊 Project Statistics

| Feature | Status |
|----------|--------|
| OCR | ✅ |
| AI Analysis | ✅ |
| Multi-file Upload | ✅ |
| PDF Export | ✅ |
| JSON Export | ✅ |
| CSV Export | ✅ |
| Search Claims | ✅ |
| Background Tasks | ✅ |
| REST API | ✅ |
| Docker Support | ✅ |

---

# ⭐ Why This Project Stands Out

Unlike basic OCR applications, this project combines document processing, AI reasoning, structured extraction, and professional reporting into a complete end-to-end workflow.

It demonstrates practical skills in:

- Artificial Intelligence
- OCR
- Backend Development
- Frontend Development
- REST API Design
- Database Management
- Report Generation
- Docker Containerization

making it an excellent portfolio project for AI Engineering, Python Development, and Full Stack AI roles.


---

# 🤝 Contributing

Contributions are always welcome.

If you would like to improve this project, please follow these steps.

### 1. Fork the Repository

Click the **Fork** button at the top-right of GitHub.

---

### 2. Clone Your Fork

```bash
git clone https://github.com/YOUR_USERNAME/AI-Medical-Claim-Summary-Generator.git

cd AI-Medical-Claim-Summary-Generator
```

---

### 3. Create a New Branch

```bash
git checkout -b feature/your-feature-name
```

---

### 4. Make Your Changes

Implement your feature or bug fix while maintaining code quality and documentation.

---

### 5. Commit

```bash
git add .

git commit -m "Add new feature"
```

---

### 6. Push

```bash
git push origin feature/your-feature-name
```

---

### 7. Open a Pull Request

Submit a Pull Request describing your changes.

---

# ❓ Frequently Asked Questions

### Does this application require login?

No.

The project is completely open and does not require authentication.

---

### Which OCR engine is used?

Primary OCR:

- PaddleOCR

Fallback OCR:

- Tesseract OCR

---

### Which AI model is used?

This project uses the **Groq API** to analyze extracted OCR text and generate structured medical claim summaries.

---

### Which databases are supported?

Default:

- SQLite

Future versions may support PostgreSQL.

---

### Can I deploy it?

Yes.

You can deploy it using:

- Docker
- Railway
- Render
- Azure
- AWS
- DigitalOcean
- Self-hosted Linux servers

---

### Is this project beginner friendly?

Yes.

The codebase is organized into separate backend and frontend modules, making it easy to understand and extend.

---

# 🐛 Troubleshooting

## OCR Not Working

Verify that:

- PaddleOCR is installed correctly.
- Tesseract OCR is installed and available in your system PATH.
- Uploaded documents are clear and readable.

---

## AI Analysis Failed

Check:

- Your `GROQ_API_KEY` is valid.
- Internet connectivity is available.
- API usage limits have not been exceeded.

---

## PDF Export Issues

Ensure:

- ReportLab is installed.
- Output directories exist and have write permissions.

---

## Docker Issues

Rebuild the containers:

```bash
docker compose down

docker compose up --build
```

---

# 📌 Project Status

Current Status:

**Active Development**

Future updates will include additional AI capabilities, analytics, and support for more healthcare document formats.

---

# 🗺 Roadmap

### Version 1.0

- ✅ OCR Processing
- ✅ AI Claim Summary
- ✅ Multi-file Upload
- ✅ PDF Export
- ✅ JSON Export
- ✅ CSV Export
- ✅ Search Claims
- ✅ Docker Support

---

### Planned Features

- Medical Timeline Generation
- ICD-10 Code Detection
- CPT Code Extraction
- Fraud Risk Indicators
- Medical Analytics Dashboard
- Cloud Storage Support
- PostgreSQL Support
- Multi-language OCR

---

# 🙏 Acknowledgements

This project was built using the following open-source technologies:

- FastAPI
- React
- TypeScript
- Tailwind CSS
- SQLAlchemy
- PaddleOCR
- Tesseract OCR
- Groq API
- ReportLab
- Docker

A sincere thanks to the developers and maintainers of these projects.

---

# 📄 License

This project is licensed under the **MIT License**.

See the `LICENSE` file for more information.

---

# 👨‍💻 Author

## HAFIZ MUHAMMAD HUZAIFA

**AI & Data Science Developer**

Passionate about building practical AI solutions using Python, FastAPI, React, OCR, and Large Language Models.

### Skills

- Artificial Intelligence
- Machine Learning
- Python
- FastAPI
- React
- TypeScript
- OCR
- SQL
- Data Science
- REST APIs

### GitHub

https://github.com/HuzaifaAIDev

---

# ⭐ Support

If you found this project useful:

- ⭐ Star this repository
- 🍴 Fork the repository
- 📢 Share it with others
- 💡 Suggest improvements
- 🛠️ Contribute to the project

Your support helps improve the project and encourages future development.

---

<div align="center">

## ⭐ If you like this project, don't forget to give it a Star! ⭐

**Built with ❤️ by HAFIZ MUHAMMAD HUZAIFA**

</div>