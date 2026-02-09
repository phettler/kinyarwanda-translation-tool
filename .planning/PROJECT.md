# SimplyMobilizing Translation Tool

## What This Is

A web-based document translation workflow for translating Simply Mobilizing educational materials from English to Kinyarwanda. Native speakers review translations in a side-by-side editor, and their corrections immediately improve the model. Final output matches original document layout for professional printing.

## Core Value

Native speaker corrections make the translator smarter with every edit — building a high-quality, domain-specific translation model through use.

## Requirements

### Validated

<!-- Existing capabilities from kinyarwanda-translator codebase -->

- ✓ English→Kinyarwanda translation using NLLB-200 — existing
- ✓ LoRA fine-tuning for domain adaptation — existing
- ✓ Document processing (PDF, DOCX, TXT extraction) — existing
- ✓ Batch translation with progress tracking — existing
- ✓ Translation quality metrics (BLEU, chrF++) — existing
- ✓ Human evaluation tracking and correction export — existing

### Active

<!-- New capabilities for this milestone -->

- [ ] Web interface for document upload and management
- [ ] Side-by-side translation editor (English | Kinyarwanda)
- [ ] Paragraph-level review and correction workflow
- [ ] Immediate fine-tuning from reviewer corrections
- [ ] PDF layout extraction and preservation
- [ ] DOCX output with original formatting preserved
- [ ] PDF output matching original layout for print
- [ ] Translation memory for consistent terminology
- [ ] Progress tracking across document sections

### Out of Scope

- Multi-user authentication — only 2 users (uploader + reviewer)
- Real-time collaboration — sequential workflow is fine
- Mobile app — web browser on desktop sufficient
- Speech/audio translation — text documents only
- Languages other than English→Kinyarwanda — single direction

## Context

**Organization:** Simply Mobilizing creates educational materials for mobilization training. These materials need to be translated into Kinyarwanda for Rwandan audiences.

**Existing Codebase:** The `kinyarwanda-translator` package provides a solid foundation:
- Core translation engine using NLLB-200 (600M/1.3B/3.3B model sizes)
- Document processor supporting PDF, DOCX, TXT, MD
- LoRA fine-tuning capability with training data from human corrections
- Evaluation metrics and human feedback tracking
- CLI interface (`kin-translate` command)

**Pre-trained Models Available:**
- `Nllb_finetuned_general_en_kin` — General English→Kinyarwanda
- `Nllb_finetuned_education_en_kin` — Education domain fine-tuning
- Whisper model for Kinyarwanda (potential future audio support)

**Source Documents:**
- ~10-20 PDF documents in `English\Simply Mobilizing Tools\`
- Some have original Word/InDesign source files, some are PDF-only
- Examples: "Interface Seminar Notes A5.pdf", "TUS Workbook", "ETI Workbook"

**Reference Implementation:**
- TranslateBooksWithLLMs (github.com/hydropix/TranslateBooksWithLLMs) — inspiration for chunking, format preservation, and resume functionality

## Constraints

- **PDF Layout**: Must recreate original PDF layout for print. For PDF-only sources, need to extract text positions and reconstruct.
- **Immediate Learning**: Corrections must improve model quickly (online/incremental fine-tuning), not just batch retrain.
- **Local-first**: Runs locally, no cloud dependencies for translation (models run on local GPU/CPU).
- **Browser-based**: Web interface accessible via localhost, no native app required.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Web browser interface | Accessible to non-technical reviewer | — Pending |
| Side-by-side editor | Best UX for comparing source/target | — Pending |
| Immediate fine-tuning | Faster feedback loop, model improves during session | — Pending |
| Build on existing translator | Leverage working NLLB integration and LoRA training | — Pending |
| PDF layout preservation | Required for professional print output | — Pending |

---
*Last updated: 2026-02-09 after initialization*
