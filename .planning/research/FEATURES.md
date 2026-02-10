# Feature Landscape

**Domain:** Translation Review & Correction Workflow
**Researched:** 2026-02-09
**Confidence:** MEDIUM

## Table Stakes

Features users expect. Missing = product feels incomplete.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Side-by-side editor | Industry standard for translation tools—source and target text must be visible simultaneously for accurate review | Low | Left panel: source (English), right panel: target (Kinyarwanda) with editable text area |
| Segment navigation | Translators expect keyboard shortcuts to move between segments without mouse | Low | Arrow keys (↑↓) or Ctrl+Alt+Arrow for prev/next segment. Ctrl+Enter to save and advance |
| Save/discard changes | Basic editing workflow—must be able to save corrections or revert | Low | Ctrl+S to save, Ctrl+Z to undo, Ctrl+Alt+Z to discard all changes to current segment |
| Translation Memory (TM) display | When a segment has been translated before, show the previous translation as reference | Medium | Display fuzzy matches (80-99% similar) and exact matches (100%) from past translations. Highlight differences |
| Quality assurance checks | Automated error detection prevents common mistakes from reaching print | Medium | Flag: missing punctuation, number mismatches, placeholder errors, length violations (if text expands too much) |
| Document progress tracking | Users need to know how much work remains | Low | Show "15 of 120 segments completed" or "12% complete" with counts of untranslated/reviewed/approved segments |
| Search within document | Finding specific terms or phrases in long documents is essential | Low | Ctrl+F to search both source and target text. Show results count and navigate between matches |
| Formatting preservation indicators | Users must see if formatting (bold, italics) exists in source and replicate it | Medium | Highlight formatting tags or use WYSIWYG showing actual formatting in both panels |

## Differentiators

Features that set product apart. Not expected, but valued.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Export in original format** | Translated Word stays Word, PDF stays PDF—preserves layout/formatting | Medium | Key differentiator. Most tools export to different format or lose formatting. python-docx for Word, PyMuPDF for PDF. |
| **Bilingual side-by-side export** | Generate printable two-column document (English | Kinyarwanda) | Low | Useful for training materials where both languages needed. Single Word doc with table layout. |
| Translation Memory learning | Store corrections for future documents—same phrase gets same translation | Medium | When translator corrects segment, store in SQLite. Future documents check TM before calling Gemini API. Saves cost + ensures consistency. |
| Live preview of output | See how translation will look in final document while editing | Medium | Show document preview with actual fonts/spacing. Prevents "text overflow" surprises where Kinyarwanda text doesn't fit |
| Terminology glossary with auto-suggest | Maintain consistent translation of key terms across all documents | Medium | Auto-detect terms in source text that have glossary entries. Show definition + approved translation. Warn if translator uses unapproved variant |
| Collaborative commenting | For 2-person team: reviewer can leave inline comments on specific segments | Medium | Click segment to add comment/question. Other team member sees notification. Threaded discussion per segment |
| Batch operations | Edit multiple similar segments at once | Medium | Find all segments containing "Jesus Christ" and approve them as a batch. Or propagate one correction to 15 identical segments |

## Anti-Features

Features to explicitly NOT build.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| Full document auto-translate without review | Tempting for speed, but educational materials require human judgment for cultural appropriateness and accuracy | Always require human review. Make it easy/fast to review, not easy to skip |
| Real-time collaborative editing (Google Docs style) | 2-person team doesn't need simultaneous editing of same segment—adds complexity, conflict resolution | Use commenting + version history. One person edits while other reviews |
| Automatic publication to production | Translation errors in educational materials can cause harm—need explicit approval step | Require explicit "Mark as Final" action. Then generate PDF for download, not auto-publish |
| Machine-generated "improvement" suggestions during editing | Distracting and undermines translator confidence if AI keeps suggesting changes to their corrections | Show ML suggestions once (initial translation). After human edits, respect their judgment |
| Complex role-based permissions | With 2 users, elaborate permissions are overkill and create friction | Keep it simple: both users can edit and review. Track who did what via audit log, not permissions |
| Integration with 50 MT providers | You have one model for English→Kinyarwanda. Don't add complexity of provider-switching | Focus on making YOUR model excellent through feedback loop. Integration is overhead |

## Feature Dependencies

```
Document Upload (Word/PDF)
    └──requires──> Text Extraction (python-docx, PyMuPDF)
                       └──requires──> Segment Storage (SQLite)
                                          └──requires──> Gemini API Translation
                                                             └──requires──> Side-by-side Editor

Export in Original Format
    └──requires──> Document Upload (to know original format)
    └──requires──> Segment Storage (to have translations)
    └──requires──> Format-specific writer (python-docx, PyMuPDF)

Translation Memory
    └──requires──> Segment Storage with History
    └──enhances──> Side-by-side Editor (shows matches)
    └──reduces──> Gemini API calls (cost savings)

Bilingual Export
    └──requires──> Export in Original Format
    └──enhances──> Side-by-side Editor (preview option)

Live Document Preview
    └──requires──> Export in Original Format (reuses same code)
    └──enhances──> Side-by-side Editor

Terminology Glossary
    └──requires──> Term Database
    └──enhances──> Side-by-side Editor (auto-highlighting)
    └──enhances──> Translation Memory (consistency)

Collaborative Commenting
    └──requires──> User Authentication
    └──requires──> Segment Storage
```

### Dependency Notes

- **Export in Original Format is core:** This is the main differentiator—translation tools often lose formatting
- **Translation Memory reduces Gemini costs:** Same phrase = use cached translation, don't call API
- **Live Preview reuses Export code:** Generate document, display in browser instead of downloading
- **Bilingual Export is low-hanging fruit:** Just a different template using same translation data

## MVP Recommendation

### Launch With (v1 - Current Milestone)

Minimum viable product for native speaker to review and correct translations:

- [ ] **Upload document (Word/PDF)**
- [ ] **Gemini API translation** (proven best quality for Kinyarwanda)
- [ ] **Side-by-side editor** (source + editable target)
- [ ] Segment navigation (keyboard shortcuts)
- [ ] Save/discard changes
- [ ] Document progress tracking
- [ ] **Export in original format** (Word→Word, PDF→PDF) — CORE DIFFERENTIATOR
- [ ] Basic Translation Memory (store corrections for reuse)
- [ ] Search within document

**Rationale:** These features enable the core workflow: upload document → Gemini translates → review side-by-side → correct errors → export in same format. Gemini handles translation quality; we focus on UX and format preservation.

### Add After Validation (v1.1-v1.5)

Features to add once core workflow is proven:

- [ ] Bilingual export option (v1.1) — Two-column English|Kinyarwanda document
- [ ] Live document preview (v1.1) — Prevents layout surprises
- [ ] Terminology glossary (v1.2) — Ensures consistency across documents
- [ ] Collaborative commenting (v1.3) — Enables async discussion between 2 reviewers
- [ ] Basic QA checks (v1.4) — Numbers, placeholders, missing punctuation
- [ ] Batch operations (v1.5) — Efficiency for repetitive corrections

**Triggers:**
- Add Bilingual Export after first request for side-by-side printed materials
- Add Live Preview after first complaint about text overflow in exported docs
- Add Glossary after finding inconsistent term translations across documents

### Future Consideration (v2+)

Features to defer until product-market fit established:

- [ ] Cultural context assistant — High complexity, need more documents to train on cultural patterns
- [ ] Multi-language support — Currently only English→Kinyarwanda. Add French→Kinyarwanda later if needed
- [ ] Audio translation workflow — For video content, but out of scope for PDF documents
- [ ] Advanced analytics dashboard — Translation speed, error rates, model improvement over time

**Why defer:**
- Cultural assistant needs significant AI investment and training data from Kinyarwanda context
- Multi-language can fragment focus—master one language pair first
- Analytics are nice but don't improve translation quality directly

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|---------------------|----------|
| Document upload (Word/PDF) | HIGH | LOW | P1 |
| Gemini API translation | HIGH | LOW | P1 |
| Side-by-side editor | HIGH | MEDIUM | P1 |
| **Export in original format** | HIGH | MEDIUM | P1 |
| Segment navigation | HIGH | LOW | P1 |
| Save/discard changes | HIGH | LOW | P1 |
| Document progress tracking | MEDIUM | LOW | P1 |
| Search within document | MEDIUM | LOW | P1 |
| Translation Memory | HIGH | MEDIUM | P1 |
| **Bilingual export** | MEDIUM | LOW | P2 |
| Live document preview | MEDIUM | LOW | P2 |
| Terminology glossary | MEDIUM | MEDIUM | P2 |
| Basic QA checks | MEDIUM | MEDIUM | P2 |
| Collaborative commenting | LOW | MEDIUM | P2 |
| Batch operations | MEDIUM | MEDIUM | P2 |
| Advanced analytics | LOW | HIGH | P3 |

**Priority key:**
- P1: Must have for launch (core workflow: upload → translate → review → export)
- P2: Should have, add when possible (efficiency + quality improvements)
- P3: Nice to have, future consideration (advanced features)

## Competitor Feature Analysis

| Feature | Smartcat | MemoQ | Crowdin | Our Approach |
|---------|----------|-------|---------|--------------|
| Side-by-side editor | Yes (cloud) | Yes (desktop) | Yes (cloud) | Web-based, simplified for small team |
| Translation Memory | Yes (server TM) | Yes (local + server) | Yes (cloud TM) | Yes, SQLite-based, reduces Gemini API calls |
| Live collaboration | Yes (real-time) | Limited | Yes (real-time) | Async via comments (avoid complexity) |
| QA checks | Advanced | Advanced | Good | Basic initially, expand later |
| **Export in original format** | Limited | Yes | Limited | **Yes—Word→Word, PDF→PDF (key differentiator)** |
| **Bilingual export** | No | Limited | No | **Yes—side-by-side two-column document** |
| Kinyarwanda quality | Generic MT | Generic MT | Generic MT | **Gemini 2.0 Flash (best tested quality)** |
| Pricing model | Per-word SaaS | License + support | Per-string SaaS | Self-hosted, Gemini API (~$0.003/doc) |

**Key differentiators:**
1. **Format preservation:** Export translated document in exact same format as original (most tools lose formatting or change format)
2. **Bilingual output:** Generate side-by-side English|Kinyarwanda documents for training materials
3. **Kinyarwanda quality:** Gemini 2.0 Flash tested and proven superior to NLLB and generic MT for this language pair

## Small Team Considerations

With 2 people and 10-20 documents:

**Simplifications vs enterprise tools:**
- No complex role permissions—both users have same access
- No project management overhead—simple document list
- No elaborate approval workflows—direct edit → generate PDF
- Cloud-based but can run on local network if preferred

**What matters for small teams:**
- Fast to learn—minimal training needed
- Reliable—downtime affects entire team
- Efficient—keyboard shortcuts, smart defaults
- Focused—only features that serve the workflow

**What doesn't matter:**
- Scalability to 1000 users—not needed
- Multi-tenancy—single organization
- Enterprise integrations—standalone tool
- Billing/licensing complexity—simple setup

## Sources

**CAT Tools and Translation Interfaces (MEDIUM confidence):**
- [CAT Tools Guide 2026](https://www.pairaphrase.com/blog/cat-tools) — Comprehensive overview of CAT tool features
- [CAT Tools Features 2026](https://geotargetly.com/blog/cat-tools) — Industry standard features
- [Smartling CAT Tools Comparison](https://www.smartling.com/blog/cat-tools) — Pros/cons of leading tools
- [Computer-Assisted Translation Complete Guide](https://www.motionpoint.com/blog/computer-assisted-translation-cat-a-complete-guide/) — CAT fundamentals

**Side-by-Side Editors (MEDIUM confidence):**
- [Document Translation Software Features 2026](https://www.pairaphrase.com/blog/best-document-translation-software-features) — Side-by-side best practices
- [SimpleLocalize Translation Editor](https://simplelocalize.io/translation-editor/) — Editor implementation examples
- [Crowdin Editor Overview](https://support.crowdin.com/online-editor/) — Modern editor features

**Translation Memory Systems (MEDIUM confidence):**
- [Translation Memory Ultimate Guide 2026](https://www.pairaphrase.com/blog/what-is-translation-memory) — TM fundamentals
- [Translation Memory at Lokalise](https://lokalise.com/blog/translation-memory/) — How TM works
- [AI Translation Trends 2026](https://poeditor.com/blog/ai-translation-trends-2026/) — Future of TM + AI

**Human-in-the-Loop Workflows (MEDIUM confidence):**
- [AI Localization Workflow 2026](https://crowdin.com/blog/ai-localization) — Automated workflows
- [Human-in-the-Loop AI Translation at LILT](https://lilt.com/blog/human-in-the-loop-ai-translation) — Continuous feedback loops
- [ModernMT Human-in-the-Loop](https://www.modernmt.com/human-in-the-loop) — Real-time learning implementation
- [Hybrid Translation Workflow 2026](https://www.tomedes.com/translator-hub/the-best-hybrid-translation-workflow-for-2026) — Best practices
- [Human-in-the-Loop AI Translation 2025](https://www.tomedes.com/translator-hub/human-in-the-loop-ai-translation) — How it works

**Correction Feedback and Learning (MEDIUM-LOW confidence):**
- [AI Translation Trends 2026](https://poeditor.com/blog/ai-translation-trends-2026/) — Correction feedback trends
- [Reinforcement Learning for Translation](https://translated.com/resources/reinforcement-learning-for-translation-learning-from-feedback) — Learning from feedback
- [Light-Weight Feedback Research](https://slator.com/researchers-improve-ai-translation-by-having-translators-give-light-weight-feedback/) — Minimal feedback approaches

**PDF Layout Preservation (MEDIUM confidence):**
- [Translate Document Keep Formatting 2026](https://www.pairaphrase.com/blog/how-to-translate-document-keep-formatting) — Format preservation techniques
- [Translate PDF Without Losing Formatting](https://blog.laratranslate.com/translate-pdf-without-losing-formatting/) — 8 best tools
- [PDF Translate Keep Formatting](https://smallpdf.com/blog/can-translate-pdf-keeping-formatting-intact) — Technical challenges

**Keyboard Shortcuts & Navigation (HIGH confidence):**
- [TranslatePress Keyboard Shortcuts](https://translatepress.com/docs/translation-editor/keyboard-shortcuts-in-translation-editor/) — Standard shortcuts
- [SimpleLocalize Keyboard Shortcuts](https://simplelocalize.io/blog/posts/translation-editor-keyboard-shortcuts/) — Editor navigation
- [Crowdin Editor Overview](https://support.crowdin.com/online-editor/) — Customizable hotkeys

**Quality Assurance (MEDIUM confidence):**
- [Translation Quality Assurance Best Practices](https://lokalise.com/blog/translation-quality-assurance-best-practices/) — QA fundamentals
- [Translation QA at Crowdin](https://crowdin.com/blog/translation-quality-assurance) — Automated QA checks
- [Translation Quality Assurance at Lokalise](https://lokalise.com/product/translation-quality-assurance/) — QA tool features

**Collaboration Tools for Small Teams (MEDIUM confidence):**
- [Translation Collaboration Tools 2026](https://www.pairaphrase.com/blog/best-translation-collaboration-tools) — Collaboration features
- [POEditor Translation Management](https://poeditor.com/) — Small team TMS
- [Lokalise Collaborative Translation](https://lokalise.com/product/collaborative-translation/) — Team collaboration

**Educational Content Translation (MEDIUM confidence):**
- [Translation Guidelines Best Practices 2026](https://www.convey911.com/blog/translation-guidelines?hs_amp=true) — Best practices framework
- [Cultural Adaptation Marketing 2026](https://koanthic.com/en/cultural-adaptation-marketing-best-practices-guide-2026/) — Cultural adaptation approach
- [Translating Educational Materials](https://www.asaptranslate.com/blog/how-to-translate-educational-materials-for-global-learners) — Educational translation strategies

---
*Feature research for: Translation Review & Correction Workflow (Simply Mobilizing)*
*Researched: 2026-02-09*
*Confidence: MEDIUM (industry patterns verified across multiple sources, specific to small-team educational context)*
