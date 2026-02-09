# SimplyMobilizing Translation Tool

A full-stack document translation application with a React frontend and FastAPI backend, using Google's Gemini API for translations.

## Prerequisites

- Python 3.10+
- Node.js 18+
- Google Gemini API key

## Setup

### 1. Environment Variables

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your_gemini_api_key_here
```

### 2. Backend Setup

```bash
cd translation-tool/backend

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd translation-tool/frontend

# Install dependencies
npm install
```

## Running the Application

### Start Backend (Terminal 1)

```bash
cd translation-tool/backend
python run.py
```

Backend runs at: http://127.0.0.1:8000

### Start Frontend (Terminal 2)

```bash
cd translation-tool/frontend
npm run dev
```

Frontend runs at: http://localhost:5173

## Usage

1. Open http://localhost:5173 in your browser
2. Upload a document (.docx)
3. Review extracted segments
4. Translate segments using Gemini AI
5. Export the translated document

## Tech Stack

- **Frontend:** React 19, TypeScript, Vite, TanStack Query
- **Backend:** FastAPI, SQLite, python-docx
- **AI:** Google Gemini 2.0 Flash
