# Acme Support AI — Enterprise Customer Support Assistant

An enterprise-grade AI customer support chatbot built with **Python**, **Flask**, and the **Groq API (`openai/gpt-oss-120b`)**, featuring conversational memory, quick-action support prompts, automated CI/CD via **GitHub Actions**, and serverless deployment on **Vercel**.

🌐 **Live Demo:** [enterprise-support-ai-eight.vercel.app](https://enterprise-support-ai-eight.vercel.app)

![Acme Support AI Screenshot](assets/screenshot.png)

---

## Features

- **Low-Latency Enterprise Support:** Powered by Groq (`openai/gpt-oss-120b`) for fast, structured troubleshooting, billing assistance, API rate-limit documentation, and ticket escalation guidance.
- **Session & Conversation Memory:** Maintains multi-turn context across user queries with session controls (**New Session**, **Export Chat** / **Export Transcript**, and **Human Escalation**).
- **Responsive Dark UI:** Clean HTML/CSS/JavaScript frontend served directly by Flask with preset support topic chips and live response-latency indicators.
- **Automated CI/CD Pipeline:** Every push to `main` triggers GitHub Actions to run tests and deploy automatically to Vercel.

---

## Tech Stack

- **Backend:** Python 3.13, Flask
- **LLM Inference:** Groq Python SDK (`openai/gpt-oss-120b`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Testing & CI/CD:** Pytest, GitHub Actions
- **Deployment:** Vercel Serverless Functions

---

## Project Structure

```text
Enterprise Support AI/
├── .github/
│   └── workflows/
│       └── ci-cd.yml        # Automated test & Vercel deployment pipeline
├── assets/
│   └── screenshot.png       # Application UI preview
├── static/
│   ├── index.html           # Main chat interface
│   ├── script.js            # Frontend API communication & UI logic
│   └── style.css            # Application styling
├── .env.example             # Environment variable template
├── .gitignore
├── app.py                   # Flask application & API routes
├── README.md
├── requirements.txt         # Python dependencies
└── vercel.json              # Vercel deployment configuration

Local Setup & InstallationClone the repository:Bashgit clone [https://github.com/asmahassan-2210/Enterprise-Support-AI.git](https://github.com/asmahassan-2210/Enterprise-Support-AI.git)
cd "Enterprise Support AI"
Create and activate a virtual environment:Bash# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
Install dependencies:Bashpip install -r requirements.txt
Configure environment variables:Copy .env.example to .env and add your Groq API key:Code snippetGROQ_API_KEY=your_groq_api_key_here
Run the Flask server:Bashflask --app app run --debug
Open http://127.0.0.1:5000 in your browser.API EndpointsMethodEndpointDescriptionGET/Serves the Acme Support AI web interface (static/index.html)POST/api/chatAccepts { "message": "..." } and returns the AI assistant's responseDeployment & CI/CDThis repository uses .github/workflows/ci-cd.yml to automate testing and production deployment to Vercel on every push to main.Required GitHub Repository Secrets (Settings → Secrets and variables → Actions):GROQ_API_KEYVERCEL_TOKENVERCEL_ORG_IDVERCEL_PROJECT_ID(Ensure GROQ_API_KEY is also configured in Vercel → Project Settings → Environment Variables for Production.)