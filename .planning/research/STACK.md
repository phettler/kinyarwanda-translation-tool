# Technology Stack

**Project:** Simply Mobilizing Translation Workflow Tool
**Researched:** 2026-02-09 (Updated for Gemini API)
**Confidence:** HIGH

## Key Stack Decision: Gemini API for Translation

Based on empirical testing, **Gemini 2.0 Flash** provides superior Kinyarwanda translation quality. This eliminates the need for local ML infrastructure (PyTorch, CUDA, model downloads).

See: [TRANSLATION_ENGINE.md](./TRANSLATION_ENGINE.md) for testing details.

## Recommended Stack

### Translation API
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| Gemini API | 2.0 Flash | Translation engine | Best Kinyarwanda quality tested. Simple REST API. ~$0.003/document. No local ML setup. |
| requests | 2.x | HTTP client (Python) | Simple, reliable API calls to Gemini. |
| python-dotenv | 1.x | Environment config | Securely load GEMINI_API_KEY from .env |

### Backend Framework
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| FastAPI | 0.128.x | REST API backend | Modern, high-performance Python framework with async support, automatic API documentation, and excellent type validation via Pydantic. Native async for handling document processing + Gemini API calls without blocking. |
| Uvicorn | 0.34.x | ASGI server | Production-grade async server for FastAPI. Handles concurrent requests efficiently. |
| Pydantic | 2.x | Data validation | Built into FastAPI. Type-safe request/response validation. Essential for translation API contracts. |

### Frontend Framework
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| React | 19.2.x | UI framework | Industry standard with mature ecosystem. React 19 adds async transitions (perfect for translation review workflow), ref as props, and improved performance. React Server Components stable but unnecessary for this use case. |
| Vite | 7.3.x | Build tool & dev server | 2025 standard replacing create-react-app. Fast HMR, ESM-native, 31M weekly downloads. Requires Node.js 20.19+. Official FastAPI+React integration tutorials use Vite. |
| TypeScript | 5.x | Type safety | Prevents runtime errors in translation editor state management. Essential for complex UI with bidirectional text, correction tracking, and PDF coordinate mapping. |

### Text Editor Component
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| Lexical | 0.21.x+ | Rich text editor engine | Built by Meta for reliability, accessibility, and performance. Headless (no UI opinions), extensible plugin system. Better for custom translation workflows than TipTap (ProseMirror-based, heavier) or Slate (steeper learning curve). Framework-agnostic core, official React bindings. |

### State Management & Data Fetching
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| TanStack Query (React Query) | 5.90.x | Server state management | Industry standard for API data fetching/caching. Auto-handles loading states, retries, cache invalidation. Perfect for translation corrections that trigger fine-tuning jobs. Built-in devtools. 31M weekly downloads. |

### Document Processing (Python)
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| python-docx | 1.1.x | Word document read/write | Extract text from .docx, preserve formatting, export translated documents in same format. Industry standard. |
| PyMuPDF | 1.26.x | PDF extraction & generation | Fastest Python PDF library. Handles extraction with layout preservation + generation with coordinate-level control. Single library for both read and write. Essential for PDF→PDF export. |
| PyMuPDF-Layout | 0.2.x+ | Layout analysis | AI-based layout detection (tables, headers, footers). CPU-only, no GPU required. Essential for preserving educational workbook structure. |
| pymupdf4llm | 0.0.x+ | Structured extraction | Converts PDF to Markdown/JSON with reading flow preserved. Provides semantic structure for translation segmentation. |

### Database
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| SQLite | 3.x (Python stdlib) | Application data | Zero-configuration, file-based. Perfect for 1 uploader + 1 reviewer (2 users). Stores: translation pairs, correction history, document metadata, fine-tuning job status. No need for PostgreSQL complexity at this scale. Use WAL mode for concurrent reads during review. |

### Deployment & Infrastructure
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| Docker | 24.x+ | Containerization | Standard for Python+React deployment. Simplifies ML model dependencies (NLLB-200, LoRA). Official FastAPI docs + full-stack templates use Docker. |
| Docker Compose | 2.x | Multi-container orchestration | Manages FastAPI backend, React frontend, shared volumes for PDFs/models. Industry standard for small-scale deployments (1-2 users don't need Kubernetes). |
| Nginx | 1.27.x | Reverse proxy | Routes /api/* to FastAPI, serves React static files. Eliminates CORS complexity. Single entry point for users. Standard pattern in all 2025 FastAPI+React tutorials. |

### Supporting Libraries (Python)
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| python-multipart | 0.0.x | File uploads | Required for FastAPI file upload endpoints (PDF/DOCX uploads). |
| aiofiles | 24.x | Async file I/O | Non-blocking file operations during PDF processing. Prevents request timeout. |
| python-jose[cryptography] | 3.x | JWT tokens | Optional: User authentication (uploader vs reviewer roles). Only if role-based access needed. |
| DOMPurify (npm) | 3.x | XSS protection | Sanitize rich text editor output before storage. Critical security for user-editable content. |

### Supporting Libraries (Frontend)
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| axios | 1.x | HTTP client | Alternative to fetch(). Better error handling, request/response interceptors for auth tokens. Works seamlessly with TanStack Query. |
| react-pdf | 9.x | PDF viewer | Display original PDF alongside translation editor. Canvas-based rendering. Supports lazy loading for large workbooks. |
| tailwindcss | 4.x | CSS framework | Utility-first styling. Faster than custom CSS for side-by-side layout, responsive design. Integrates with Vite via PostCSS. |

### Development Tools
| Tool | Version | Purpose | Notes |
|------|---------|---------|-------|
| uv | 0.5.x+ | Python package manager | 2025 alternative to pip. Faster dependency resolution. Used in modern FastAPI tutorials. |
| ESLint | 9.x | Linting | TypeScript/React code quality. Catches common bugs (missing dependencies in useEffect, etc). |
| pytest | 8.x | Python testing | FastAPI testing. Async test support via pytest-asyncio. |

## Installation

### Backend (Python)
```bash
# Using uv (recommended)
uv pip install fastapi[standard]==0.128.2 uvicorn[standard]==0.34.0
uv pip install pymupdf==1.26.7 pymupdf-layout==0.2.0 pymupdf4llm
uv pip install python-multipart aiofiles

# Traditional pip (alternative)
pip install fastapi[standard] uvicorn[standard]
pip install pymupdf pymupdf-layout pymupdf4llm
pip install python-multipart aiofiles
```

### Frontend (Node.js)
```bash
# Requires Node.js 20.19+ or 22.12+
npm create vite@latest translation-ui -- --template react-ts
cd translation-ui

# Core dependencies
npm install @tanstack/react-query@5.90 lexical@0.21 @lexical/react
npm install axios react-pdf

# UI & Styling
npm install tailwindcss@4 postcss autoprefixer
npm install dompurify @types/dompurify

# Dev dependencies
npm install -D eslint@9 typescript@5
```

## Alternatives Considered

| Category | Recommended | Alternative | Why Not |
|----------|-------------|-------------|---------|
| Backend Framework | FastAPI | Flask | Flask lacks native async, auto-docs, and type validation. 34% slower (1,923 RPS vs 2,847). FastAPI better for ML model integration. |
| Backend Framework | FastAPI | Django REST Framework | DRF better for enterprise/auth-heavy apps. Overkill for 2-user tool. 58% slower (1,205 RPS). FastAPI's simplicity wins. |
| Frontend Build | Vite | create-react-app | CRA unmaintained since 2021. React docs now recommend Vite. Vite has 31M weekly downloads, faster HMR. |
| Text Editor | Lexical | TipTap | TipTap good but ProseMirror adds complexity. Lexical more performant, better accessibility, Meta-backed. |
| Text Editor | Lexical | Quill | Quill popular but older architecture. Lexical designed for modern React patterns (hooks, concurrent features). |
| PDF Library | PyMuPDF | pdfplumber | pdfplumber good for extraction but can't generate PDFs with layout. PyMuPDF does both. |
| PDF Library | PyMuPDF | ReportLab | ReportLab generates PDFs from scratch (no layout preservation from original). PyMuPDF reads + writes. |
| Database | SQLite | PostgreSQL | PostgreSQL overkill for 2 users, 10-20 documents. Adds deployment complexity (separate container, backups). SQLite sufficient. |
| State Management | TanStack Query | Redux/Zustand | Redux/Zustand for client state. TanStack Query specialized for server state (API data, caching, refetching). Use both if complex client state needed. |

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|-------------|
| NLLB Fine-tuned Education Model | Broken - returns English instead of Kinyarwanda. Tested 2026-02-09. | Gemini 2.0 Flash API |
| Local NLLB-200 for production | Slower, lower quality than Gemini for Kinyarwanda. Requires GPU/large downloads. | Gemini API (keep NLLB as offline fallback only) |
| create-react-app | Unmaintained since 2021. No longer recommended by React docs. Slow build times. | Vite 7.x (official React docs recommendation) |
| Node.js 18 | Reached EOL April 2025. Vite 7 requires 20.19+ or 22.12+. | Node.js 20 LTS or 22 LTS |
| Python 3.8 | FastAPI 0.115+ dropped support. Use 3.9+ for type hints improvements. | Python 3.11+ (recommended for performance) |
| marker-pdf | 100x slower than PyMuPDF (11.3s vs 0.12s). Perfect structure but kills UX for real-time review. | pymupdf4llm (0.12s, excellent quality) |
| CKEditor/TinyMCE (commercial) | $75+/month unnecessary for side-by-side translation. Lexical free, more flexible. | Lexical (open source, Meta-backed) |
| class-based React components | Deprecated pattern. React 19 optimized for functional components + hooks. | Functional components with hooks |

## Stack Patterns by Use Case

**If adding real-time collaboration (future):**
- Add WebSockets via FastAPI (uvicorn supports websockets natively)
- Use Yjs for CRDT-based text synchronization
- TanStack Query supports WebSocket subscriptions

**If scaling beyond 2 users:**
- Migrate SQLite → PostgreSQL (FastAPI abstracts DB via SQLAlchemy/SQLModel)
- Add Redis for session management + task queue
- Consider Kubernetes instead of Docker Compose

**If deploying locally (no internet):**
- Bundle NLLB-200 model weights in Docker image (~2GB)
- Use SQLite (already file-based, no network DB)
- React build served as static files via FastAPI

**If adding OCR for scanned PDFs:**
- PyMuPDF supports OCR via Tesseract integration
- Use `pymupdf.get_text("ocr")` for image-based PDFs
- Add tesseract-ocr to Docker image

## Version Compatibility

| Package A | Compatible With | Notes |
|-----------|-----------------|-------|
| FastAPI 0.128.x | Pydantic 2.11+ | FastAPI 0.115.10+ required for Pydantic 2.11 compatibility |
| FastAPI 0.128.x | Starlette 0.40+ | FastAPI 0.115+ upgraded Starlette range |
| Vite 7.x | Node.js 20.19+, 22.12+ | Node.js 18 unsupported (EOL April 2025) |
| React 19.x | TypeScript 5.x | React 19 requires TS 5.0+ for type safety |
| PyMuPDF-Layout 0.2+ | PyMuPDF 1.24+ | Layout extension requires recent PyMuPDF |
| pymupdf4llm 0.0.x | PyMuPDF-Layout 0.2+ | Full layout support since PyMuPDF-Layout 0.2.0 |
| TanStack Query 5.x | React 18+ | React 19 compatible, uses concurrent features |
| Lexical 0.21+ | React 18+ | React 19 compatible, tests concurrent mode |

## Architecture Integration Notes

### FastAPI + React Communication
- FastAPI runs on `localhost:8000` (backend API)
- Vite dev server on `localhost:5173` (frontend)
- Vite proxy config forwards `/api/*` → FastAPI (dev mode)
- Nginx reverse proxy in production (single domain, no CORS)

### Document Processing Pipeline
1. Upload document (Word/PDF) → FastAPI endpoint → Save to `data/uploads/`
2. Extract text:
   - Word: python-docx extracts paragraphs with formatting metadata
   - PDF: PyMuPDF extracts text + layout → `pymupdf4llm.to_markdown()`
3. Segment by paragraph → **Gemini 2.0 Flash API** translation
4. Store source/target pairs in SQLite with document coordinates
5. React displays side-by-side: original text + editable translation (Lexical)
6. User corrections → POST to FastAPI → Update SQLite + Translation Memory
7. Export in original format:
   - Word→Word: python-docx replaces text preserving formatting
   - PDF→PDF: PyMuPDF overlays text at original coordinates

### State Flow
```
User uploads document
  ↓
FastAPI extracts text segments
  ↓
Gemini API translates segments (batch)
  ↓
Side-by-side display in React

User edits translation (Lexical)
  ↓
TanStack Query mutation (debounced)
  ↓
FastAPI PATCH /translations/{id}
  ↓
SQLite update + Translation Memory
  ↓
TanStack Query invalidation
  ↓
UI reflects saved state

User clicks Export
  ↓
FastAPI generates document in original format
  ↓
Download translated Word/PDF
```

## Sources

**HIGH Confidence (Official Docs + Releases):**
- [FastAPI Releases](https://github.com/fastapi/fastapi/releases) - Version 0.128.2, 0.115.x series verified
- [React 19.2 Release](https://react.dev/blog/2025/10/01/react-19-2) - October 2025, latest 19.2.3
- [Vite 7.0 Release](https://vite.dev/blog/announcing-vite7) - June 24, 2025
- [PyMuPDF Documentation](https://pymupdf.readthedocs.io/en/latest/) - Version 1.26.7 verified
- [PyMuPDF-Layout Tutorial](https://pymupdf.io/blog/pymupdf-layout-tutorial) - Official extension docs
- [TanStack Query NPM](https://www.npmjs.com/package/@tanstack/react-query) - Version 5.90.20

**MEDIUM Confidence (Web Search + Multiple Sources):**
- [Top 10 Python REST API Frameworks 2025 | BrowserStack](https://www.browserstack.com/guide/top-python-rest-api-frameworks)
- [Top 10 Python REST API Frameworks 2025 | GeeksforGeeks](https://www.geeksforgeeks.org/blogs/top-python-rest-api-frameworks/)
- [FastAPI and React in 2025 | joshfinnie.com](https://www.joshfinnie.com/blog/fastapi-and-react-in-2025/)
- [I Tested 7 Python PDF Extractors (2025 Edition) | Medium](https://onlyoneaman.medium.com/i-tested-7-python-pdf-extractors-so-you-dont-have-to-2025-edition-c88013922257)
- [10 Top Rich Text Editors for React 2025 | DEV](https://dev.to/joodi/10-top-rich-text-editors-for-react-developers-in-2025-5a2m)
- [Which is the best React rich text editor? | Contentful](https://www.contentful.com/blog/react-rich-text-editor/)
- [React Query vs TanStack Query vs SWR: A 2025 Comparison | Refine](https://refine.dev/blog/react-query-vs-tanstack-query-vs-swr-2025/)
- [Optimizing In-Browser PDF Rendering | Joyfill](https://joyfill.io/blog/optimizing-in-browser-pdf-rendering-viewing)
- [FastAPI in Containers - Docker | FastAPI Docs](https://fastapi.tiangolo.com/deployment/docker/)
- [Full Stack FastAPI Template | GitHub](https://github.com/fastapi/full-stack-fastapi-template)
- [SQLite Appropriate Uses](https://sqlite.org/whentouse.html)
- [Offline-first frontend apps 2025 | LogRocket](https://blog.logrocket.com/offline-first-frontend-apps-2025-indexeddb-sqlite/)

---
*Stack research for: Translation workflow with web UI, PDF layout preservation, and immediate fine-tuning*
*Researched: 2026-02-09*
*Confidence: HIGH (versions verified from official sources, patterns verified from 2025 tutorials)*
