# Week 5 Day 3 – Enterprise Document RAG & Hybrid Search

## 1. Project Overview

This project implements an Enterprise Document Retrieval-Augmented Generation (RAG) system with multi-source document ingestion, PostgreSQL integration, BM25 keyword search, vector search, and hybrid search using Reciprocal Rank Fusion (RRF).

## 2. Technologies Used

- Python
- FastAPI
- PostgreSQL
- ChromaDB
- BM25 (rank_bm25)
- Vector Search
- Reciprocal Rank Fusion (RRF)
- PyPDF
- Pandas
- Scikit-learn

## 3. Project Structure

```text
Week5_Day3_tasks/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── ingestion.py
│   ├── sql_tools.py
│   ├── router.py
│   ├── main.py
│   ├── bm25_search.py
│   ├── vector_search.py
│   ├── hybrid_search.py
│   └── evaluation.py
│
├── data/
│   ├── csv/
│   ├── policies/
│   └── chroma/
│
├── results/
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## 4. Part 1 – Enterprise Document RAG

### Task 1: Multi-Source Ingestion

- Ingested multiple PDF policy documents.
- Ingested CSV employee data.
- Implemented incremental ingestion using SHA-256 file hashing.
- Stored document chunks and metadata in ChromaDB.
- Generated an ingestion summary.

### Task 2: PostgreSQL Integration

Created PostgreSQL tables:

- Employees
- Leaves
- Payslips

Implemented SQL functions:

- `get_leave_balance()`
- `get_payslip()`
- `count_employees()`

Implemented query routing:

- Policy questions → RAG
- Employee data questions → SQL
- Mixed questions → Both RAG and SQL

Tested the system using eight questions.

## 5. Part 2 – Hybrid Search

### Task 1: BM25 and Vector Search

Implemented:

- BM25 keyword search.
- Vector similarity search using ChromaDB.
- Top-3 document retrieval.
- Search result evaluation.

### Task 2: Hybrid Search Using RRF

Implemented Reciprocal Rank Fusion to combine BM25 and vector search results.

RRF formula:

`RRF Score = 1 / (60 + rank)`

Tested different BM25 and vector search weights from 0.0 to 1.0 in increments of 0.1.

## 6. Evaluation Results

### Search Performance

| Search Method | Hit Rate @3 |
|---|---:|
| BM25 Search | 10/10 (100%) |
| Vector Search | 10/10 (100%) |
| Hybrid Search | 10/10 (100%) |

### Weight Comparison

All tested BM25 and vector weight combinations achieved 10/10 (100%) on the current evaluation dataset.

Selected balanced default:

- BM25 Weight: 0.5
- Vector Weight: 0.5

There was no unique best-performing weight because all combinations achieved the same hit rate.

## 7. How to Run the Project

### Step 1: Create and activate virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure environment variables

Create a `.env` file and configure your PostgreSQL connection and ChromaDB settings.

Do not upload your actual database password or API keys to GitHub.

### Step 4: Run database setup

```bash
python -m app.database
```

### Step 5: Run document ingestion

```bash
python -m app.ingestion
```

### Step 6: Run the search modules

```bash
python -m app.bm25_search
python -m app.vector_search
python -m app.hybrid_search
```

### Step 7: Run evaluation

```bash
python -m app.evaluation
```

### Step 8: Run the main application

```bash
uvicorn app.main:app --reload
```

## 8. Output

Evaluation results are saved in:

```text
results/search_results.csv
```

## 9. Conclusion

Successfully implemented multi-source document ingestion, PostgreSQL-based employee data retrieval, BM25 keyword search, vector search, and hybrid search using Reciprocal Rank Fusion.

The search evaluation achieved a 100% hit rate across all three search methods on the current 10-question test dataset.