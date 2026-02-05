# HR Buddy – Internal AI Chatbot & Automation Agent

An enterprise-grade AI-powered HR chatbot that streamlines employee workflows and provides instant access to HR information through natural language interactions.


## 🚀 Overview

**HR Buddy** is an AI agent designed for internal company use.
It acts as both:

**knowledge assistant** for HR FAQs
**workflow trigger** for simple HR operations (leave, balance checks, etc.)

The agent is built to be **deterministic, safe and API-friendly**.

---

## 🎯 Key Features

- ✅ Answer HR FAQs
  - Leave policy
  - Holidays
  - Benefits
  - Working hours
  - Payroll & notice period

- ✅ Detect user intent
- ✅ Trigger structured HR actions
- ✅ Ask clarifying questions when information is missing
- ✅ Return machine-readable output for UI / backend
- ✅ Fully auditable intent logs

---

## 🧠 Supported Intents

| Intent                | Description                   |
| --------------------- | ----------------------------- |
| `apply_leave`         | Apply for a leave             |
| `cancel_leave`        | Cancel an existing leave      |
| `check_leave_balance` | Fetch remaining leave balance |
| `view_holidays`       | Display company holidays      |
| `hr_faq`              | Answer general HR questions   |
| `payroll_info`        | Payroll and salary inquiries  |
| `benefits_info`       | Employee benefits information |

---

## 🧩 Architecture

This follows a Hybrid Agent Architecture:

* Knowledge Assistant Component (RAG-like for FAQs)
* Action Agent Component (for workflow automation)
* Intent Router (decides between knowledge vs. action)
* Parameter Extraction Agent (structures user inputs)

```mermaid
graph TD
    A[User Interface] --> B[HR Buddy Agent]
    B --> C[Intent Classification]
    B --> D[Parameter Extraction]
    C --> E[Response Generator]
    D --> E
    E --> F{Response Type?}
    F -->|FAQ| G[Text Response]
    F -->|Action| H[JSON Output]
    H --> I[Backend APIs]
    I --> J[HR Systems]
    G --> K[User]
    J --> L[Confirmation]
    L --> K
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+ (for FastAPI backend)
- Node.js 18+ (for Next.js frontend)
- PostgreSQL database
- Google Gemini API key
- Redis (for session management)

### Quick Start

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-org/hr-buddy.git
   cd hr-buddy
   ```

2. **Backend Setup (FastAPI)**

   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Frontend Setup (Next.js)**

   ```bash
   cd frontend
   npm install
   # or
   yarn install
   ```

4. **Configure environment**

   ```bash
   # Backend
   cp backend/.env.example backend/.env
   # Frontend
   cp frontend/.env.local.example frontend/.env.local
   # Edit both .env files with your API keys and database config
   ```

5. **Start the application**

   ```bash
   # Terminal 1 - Backend (FastAPI)
   cd backend
   uvicorn main:app --reload --port 8000

   # Terminal 2 - Frontend (Next.js)
   cd frontend
   npm run dev

   # Backend runs on http://localhost:8000
   # Frontend runs on http://localhost:3000
   ```

---


### 4. Documentation & Logging

For every detected action, the system should log:

- detected intent
- extracted parameters
- missing fields (if any)
- clarification questions asked

This is important for:

- HR compliance
- debugging
- future model improvements

---

## 🧪 Example Conversations

**User:**

> I want to take leave tomorrow.

**Agent:**

> Please confirm the leave type and whether it is a full day or half day.

---

**User:**

> Apply casual leave tomorrow, full day.

**Agent (JSON only):**

```json
{
  "intent": "apply_leave",
  "confidence": 0.9,
  "parameters": {
    "from_date": "2026-02-06",
    "to_date": "2026-02-06",
    "leave_type": "casual",
    "duration": "full_day"
  }
}

```

**Made with ❤️ by the Internal Tools Team**

_For internal use only. This software contains proprietary information._
