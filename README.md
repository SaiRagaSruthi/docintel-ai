
# DocIntel AI

### From Unstructured Documents to Trusted Data

DocIntel AI is a local-first intelligent document processing
system that transforms scanned receipts into structured,
validated and human-approved records.

Instead of treating AI-generated information as automatically
correct, the system combines OCR, structured LLM extraction,
rule-based validation, human verification and database auditing.

## The Problem

Traditional OCR systems convert document images into text,
but noisy recognition and ambiguous financial information can
introduce errors into downstream business applications.

DocIntel AI addresses this problem through a controlled
extraction and verification workflow.

## System Architecture

```mermaid
flowchart TD
    A[Receipt Image] --> B[Tesseract OCR - PSM 6]
    B --> C[Qwen3 4B via Ollama]
    C --> D[Structured JSON Extraction]
    D --> E[Validation Engine]
    E --> F[Human Verification]
    F --> G[Approval]
    G --> H[SQLite Database]
    H --> I[Audit Trail and Dashboard]
```

## Key Features

- Local LLM inference without paid API keys
- OCR-based document information extraction
- Pydantic schema-constrained JSON generation
- Field-level validation and conflicting amount detection
- Human-in-the-loop correction and approval
- SHA-256-based prevention of duplicate image storage
- SQLite database integration
- Original prediction and approval audit trail
- Interactive Streamlit interface

## Technology Stack

| Component | Technology |
|---|---|
| Programming | Python 3.12 |
| OCR | Tesseract |
| Image Processing | Pillow |
| Local LLM | Qwen3 4B |
| Model Serving | Ollama |
| Data Validation | Pydantic, Python |
| Database | SQLite |
| Web Interface | Streamlit |
| Version Control | Git |

## Dataset

The project uses the ICDAR 2019 SROIE receipt dataset.

Dataset source:
https://huggingface.co/datasets/jsdnrs/ICDAR2019-SROIE

- Development subset: 10 receipts
- Held-out test subset: 30 receipts
- Extracted fields: company, date, address and total

The downloaded receipt images and annotations are not
included in this repository.

## Engineering Experiments

Multiple extraction configurations were evaluated on the
same 10-document development subset.

| Experiment | Accuracy |
|---|---:|
| Baseline OCR + LLM | 37.50% |
| Prompt and normalization optimization | 47.50% |
| Tesseract PSM 6 | 60.00% |
| Tesseract PSM 11 | 37.50% |

PSM 6 was selected based on development performance.

The optimized pipeline achieved a 22.5 percentage-point
improvement over the original development baseline.

## Held-Out Test Results

The selected pipeline was evaluated on 30 previously
unused test receipts.

| Metric | Result |
|---|---:|
| Company accuracy | 63.33% |
| Date accuracy | 56.67% |
| Address accuracy | 20.00% |
| Total accuracy | 73.33% |
| Overall field-level accuracy | 53.33% |
| Average processing time | 2.71 seconds |
| Processing failures | 0 of 30 |

Accuracy is measured using normalized exact field matching
against dataset annotations, before human correction.

Processing success does not imply extraction correctness.

## Installation

Prerequisites:

- Python 3.12
- Git
- Tesseract OCR
- Ollama

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Download the local model:

```bash
ollama pull qwen3:4b
```

Ensure Ollama is running before launching the application.

## Run the Application

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

Upload a receipt, process the document, verify the extracted
information and approve the corrected record.

## Reproduce the Final Evaluation

Download the receipt dataset:

```bash
python download_data.py
```

Run the selected pipeline on the test subset:

```bash
OCR_PSM=6 python -c 'from evaluate import evaluate_dataset; evaluate_dataset("data/test")'
```

Results are generated locally under data/results.

## Project Structure

```text
docintel-ai/
├── app.py
├── ai_extraction.py
├── ocr_extraction.py
├── image_preprocessing.py
├── validation.py
├── database.py
├── review_receipt.py
├── evaluate.py
├── error_analysis.py
├── download_data.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Current Limitations

- OCR recognition errors affect extraction accuracy.
- Address extraction requires significant improvement.
- Rule-based validation cannot detect all incorrect outputs.
- Duplicate detection identifies matching image content,
  not different photographs of the same receipt.
- The evaluation dataset is limited in size.
- Human verification is mandatory before record approval.

## Future Enhancements

- Multimodal vision-language models
- Layout-aware document understanding
- Bounding-box-based field extraction
- Confidence calibration and risk-based review
- Batch document processing
- REST API deployment using FastAPI
- Expanded evaluation and automated testing

## Author

Sai Raga Sruthi Nalagandla

AI Engineering | Data Engineering | Enterprise Applications
