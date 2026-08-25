# AI Code Reviewer

An interactive, premium, developer-focused **AI Code Reviewer** application. Built as a dark-theme, IDE-style workspace, it provides static AST diagnostics, algorithmic complexity estimation, and structured LLM refactoring reviews for **Python**, **C++**, and **Java** code.

---

## Tech Stack

* **Frontend**: React + Vite + Vanilla CSS (Aesthetic glassmorphism, responsive grid) + Monaco Editor.
* **Backend**: Python + FastAPI + Uvicorn + Pydantic validation.
* **AI Engine**: Google Gemini API (`gemini-1.5-flash`) via structured JSON responses + Offline Mock Fallback Engine.
* **Static Analyzers**: AST compiler tree traversals (Python) & Lexical scanner heuristics (C++/Java).

---

## Features

* **Monaco IDE Editor**: Full-featured code editor with syntax highlighting, automatic indentation, and sample templates for Python, C++, and Java.
* **Dynamic Analysis Tabs**:
  * **Summary**: High-level explanation, deterministic token metrics, static analysis diagnostics, and Big-O complexity bounds.
  * **Issues & Bugs**: Safety vulnerabilities and code smells categorized by severity (Critical, Warning, Info) with line targets.
  * **Optimizations**: Code speedups and readability suggestions.
  * **Optimized Code**: A side-by-side read-only Monaco Editor displaying the fully optimized refactored version with a clipboard copy utility.
* **Dual Operation Mode**:
  * **Online Mode**: Uses your `GEMINI_API_KEY` to trigger live, autoregressive AI code refactoring.
  * **Mock Offline Mode**: Run locally out of the box without any API configuration. Generates mock feedback aligned with static AST results.

---

## Project Structure

```text
ai-code-reviewer/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── CodeEditor.jsx
│   │   │   ├── ReviewResults.jsx
│   │   │   ├── ComplexityCard.jsx
│   │   │   └── Header.jsx
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── backend/
│   ├── analyzers/
│   │   ├── __init__.py
│   │   ├── base_analyzer.py
│   │   ├── python_analyzer.py
│   │   └── cpp_java_analyzer.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── ai_reviewer.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── review.py
│   ├── main.py
│   └── requirements.txt
├── docs/
│   └── architecture.md
├── README.md
├── .gitignore
└── .env.example
```

---

## Installation & Setup

### Prerequisites
* Python 3.10 or higher
* Node.js 18.x or higher (with npm)

### 1. Backend Setup
Navigate into the backend project workspace:
```bash
cd backend
```

Create a virtual environment:
```bash
# Windows Powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install requirements:
```bash
pip install -r requirements.txt
```

Set up environment variables:
Create a `.env` file in the `backend/` directory by copying `.env.example`:
```bash
copy .env.example .env
```
Open `.env` and configure your API key (if you want live Gemini reviews):
```ini
GEMINI_API_KEY=your_actual_gemini_api_key_here
PORT=8000
HOST=127.0.0.1
ENVIRONMENT=development
```
*Note: If `GEMINI_API_KEY` is left blank, the server runs in Offline Mock Mode.*

Start the FastAPI server:
```bash
python -m backend.main
# Server starts at http://localhost:8000
```

### 2. Frontend Setup
Open a new terminal window and navigate into the `frontend/` workspace:
```bash
cd frontend
```

Install packages:
```bash
npm install
```

Start the Vite development server:
```bash
npm run dev
# Vite client starts at http://localhost:5173
```

---

## API Documentation

### 1. Health Status
Check if the API is operational and check its current LLM configuration.

* **Endpoint**: `GET /health`
* **Response Payload**:
```json
{
  "status": "healthy",
  "mock_mode": false,
  "environment": "development"
}
```

### 2. Code Review Analysis
Submit code for static analysis and AI code review.

* **Endpoint**: `POST /api/review`
* **Request Schema**:
```json
{
  "code": "def my_func(n):\n  for i in range(n):\n    print(i)",
  "language": "python",
  "rules": "Ensure it complies with PEP 8 and checks bounds."
}
```
* **Response Schema**:
```json
{
  "explanation": "Summarized code description...",
  "bugs": [
    {
      "severity": "warning",
      "category": "performance",
      "line": 3,
      "description": "Log output check...",
      "suggestion": "Migrate system logs..."
    }
  ],
  "improvements": ["Styling rules..."],
  "optimizations": ["Memory reuse rules..."],
  "complexity": {
    "time": "O(N)",
    "space": "O(1)",
    "explanation": "Single loop detected."
  },
  "static_analysis": {
    "metrics": {
      "total_lines": 3,
      "logical_lines": 3,
      "character_count": 48,
      "estimated_tokens": 12
    },
    "complexity": {
      "time": "O(N)",
      "space": "O(1)",
      "explanation": "Single level loop detected."
    },
    "issues": []
  },
  "optimized_code": "optimized code here..."
}
```

---

## Limitations

1. **Static Scans**: Heuristics for C++ and Java are regex block-scanners. They may skip edge-case templates (e.g., loops formatted on a single line without brackets).
2. **Deterministic Big-O limits**: Recursive Big-O estimation assumes the recursion depth is linear `O(N)`. It does not detect logarithmic recursion branches (`O(log N)` or `O(2^N)`) statically. The Gemini LLM reviewer corrects these estimations during online mode.
3. **Sandbox execution**: The system does not execute code inputs on the local system, which is a major safety feature. Thus, runtime profile metrics are estimated.

---

## Future Roadmap

* **AST parsing for C++ & Java**: Integrate PyCParser or Clang AST compilers for professional static scopes.
* **Diff Highlighting**: Integrate standard side-by-side Monaco diff editors (`MonacoDiffEditor`) to visualize line-by-line insertions and deletions.
* **Docker Deployment**: Containerize backend and frontend with Docker Compose for single-command launches.
