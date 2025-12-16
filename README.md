# Choose Your Own Adventure AI - Complete Production Application

A secure, scalable web application that generates interactive choose-your-own-adventure stories using AI.

## ✨ Features

- **AI-Powered Storytelling**: Generates unique, immersive stories on-the-fly using LLMs (OpenAI/LangChain).
- **Interactive Gameplay**: Users make choices that shape the narrative path in real-time.
- **Cybersecurity Best Practices**:
  - **Argon2id Hashing**: Industry-standard password protection.
  - **Honeytoken Defense**: Active deception to trap attackers.
  - **Immutable Audit Logs**: Forensic tracking of critical events.
  - **LLM Guardrails**: Prevention against prompt injection attacks.
  - **JWT Authentication**: Stateless, secure session management.
- **Modern UI**: Built with Streamlit for a responsive, dark-mode "gaming" aesthetic.
- **Robust Backend**: FastAPI application with SQLAlchemy ORM, Rate Limiting, and WAF middleware.

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+ (for frontend development)
- OpenAI API Key

### Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/yourusername/choose-your-own-adventure-ai.git
    cd choose-your-own-adventure-ai
    ```

2.  **Run the Setup Script** (Recommended)
    Double-click `setup.bat` (Windows) to automatically install dependencies and set up environment variables.

3.  **Manual Setup** (Alternative)
    ```bash
    # Backend
    cd backend
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    
    # Frontend (Optional / Dev)
    cd ../frontend
    npm install
    ```

### Running the App

1.  **Start the Backend & Game UI**
    Double-click `start.bat`.

    OR run manually:
    ```bash
    # Terminal 1 - Backend API
    cd backend
    python main.py
    
    # Terminal 2 - Game UI
    cd backend
    streamlit run app.py
    ```

2.  **Access the App**
    - Game Interface: [http://localhost:8501](http://localhost:8501)
    - API Documentation: [https://localhost:8000/docs](https://localhost:8000/docs)

## 🛡️ Security Architecture

| Feature | Implementation | Purpose |
| :--- | :--- | :--- |
| **Auth** | JWT + Argon2id | Secure, stateless identity and password storage. |
| **WAF** | Custom Middleware | Blocks malicious User-Agents and large payloads. |
| **Audit** | SQLite `audit_logs` | Records login attempts, admin actions, and errors. |
| **Decoy** | `/api/admin/system-reset` | Honeytoken endpoint that bans IP addresses upon access. |
| **AI Safety** | Input Filtering | Blocks prompts containing injection patterns. |

## 📂 Project Structure

```
├── backend/
│   ├── app.py              # Streamlit Frontend Application
│   ├── main.py             # FastAPI Backend Entrypoint
│   ├── core/               # Security, Config, and AI Logic
│   ├── models/             # Database Models (Audit, User, Story)
│   ├── routers/            # API Endpoints
│   └── scripts/            # SSL Generation & Utilities
├── frontend/               # React Frontend (Alternative UI)
└── ...
```

---

**Built with ❤️ using Python, React, and AI**
