
import hashlib
import json
import time
import csv

from pathlib import Path
from pypdf import PdfReader
import chromadb

from app.config import (
    PDF_DIR,
    CSV_DIR,
    HASH_FILE,
    CHROMA_DIR,
    COLLECTION_NAME
)


# ChromaDB connection
client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


# Calculate SHA256 hash
def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for block in iter(
            lambda: file.read(4096), b""
        ):
            sha256.update(block)

    return sha256.hexdigest()


# Load previous hashes
def load_hashes():

    if HASH_FILE.exists():

        with open(HASH_FILE, "r") as file:
            return json.load(file)

    return {}


# Save hashes
def save_hashes(hashes):

    HASH_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(HASH_FILE, "w") as file:
        json.dump(hashes, file, indent=4)


# Split text into chunks
def split_text(
    text,
    chunk_size=150,
    overlap=30
):

    text = " ".join(text.split())

    chunks = []

    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        chunks.append(text[start:end])

        if end == len(text):
            break

        start = end - overlap

    return chunks


# Extract PDF text
def extract_pdf(file_path):

    reader = PdfReader(str(file_path))

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


# Process PDF
def process_pdf(file_path, hashes):

    file_hash = calculate_hash(file_path)

    key = str(file_path.resolve())

    # Skip unchanged files
    if hashes.get(key) == file_hash:

        print("Skipped unchanged PDF:", file_path.name)

        return 0, True

    # Remove old chunks from this file
    existing = collection.get(
        where={
            "source": file_path.name
        }
    )

    if existing["ids"]:

        collection.delete(
            ids=existing["ids"]
        )

    # Extract text
    text = extract_pdf(file_path)

    chunks = split_text(text)

    if not chunks:

        print("No text extracted:", file_path.name)

        return 0, False

    ids = [
        f"{file_path.stem}_{i}_{file_hash[:10]}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "source": file_path.name,
            "source_type": "pdf",
            "chunk": i + 1
        }
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        metadatas=metadatas
    )

    hashes[key] = file_hash

    print("Processed PDF:", file_path.name)

    return len(chunks), False


# Process CSV
def process_csv(file_path, hashes):

    file_hash = calculate_hash(file_path)

    key = str(file_path.resolve())

    # Skip unchanged files
    if hashes.get(key) == file_hash:

        print("Skipped unchanged CSV:", file_path.name)

        return 0, True

    # Remove old chunks
    existing = collection.get(
        where={
            "source": file_path.name
        }
    )

    if existing["ids"]:

        collection.delete(
            ids=existing["ids"]
        )

    documents = []

    metadatas = []

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row_number, row in enumerate(
            reader,
            start=1
        ):

            row_text = " | ".join(
                f"{key}: {value}"
                for key, value in row.items()
            )

            documents.append(row_text)

            metadatas.append({
                "source": file_path.name,
                "source_type": "csv",
                "row": row_number
            })

    if documents:

        ids = [
            f"{file_path.stem}_{i}_{file_hash[:10]}"
            for i in range(len(documents))
        ]

        collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )

    hashes[key] = file_hash

    print("Processed CSV:", file_path.name)

    return len(documents), False


# Main ingestion
def run_ingestion():

    start_time = time.perf_counter()

    hashes = load_hashes()

    pdf_chunks = 0
    csv_chunks = 0

    pdf_files = 0
    csv_files = 0

    skipped = 0
    invalid_pdfs = 0

    print("\n========== MULTI SOURCE INGESTION ==========")

    # Create directories if missing
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    CSV_DIR.mkdir(parents=True, exist_ok=True)

    # Process PDFs
    for file_path in sorted(PDF_DIR.iterdir()):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() != ".pdf":
            continue

        # Validate actual PDF format
        with open(file_path, "rb") as file:
            header = file.read(5)

        if header != b"%PDF-":

            print("Invalid PDF skipped:", file_path.name)

            invalid_pdfs += 1

            continue

        pdf_files += 1

        count, was_skipped = process_pdf(
            file_path,
            hashes
        )

        pdf_chunks += count

        if was_skipped:
            skipped += 1

    # Process CSVs
    for file_path in sorted(CSV_DIR.glob("*.csv")):

        if not file_path.is_file():
            continue

        csv_files += 1

        count, was_skipped = process_csv(
            file_path,
            hashes
        )

        csv_chunks += count

        if was_skipped:
            skipped += 1

    # Save hashes
    save_hashes(hashes)

    elapsed = time.perf_counter() - start_time

    # Print summary
    print("\n========== INGESTION SUMMARY ==========")

    print(f"PDF Files: {pdf_files}")
    print(f"PDF Chunks: {pdf_chunks}")

    print(f"CSV Files: {csv_files}")
    print(f"CSV Chunks: {csv_chunks}")

    print(f"Invalid PDFs: {invalid_pdfs}")

    print(f"Skipped unchanged: {skipped}")

    print(
        f"Total ChromaDB documents: {collection.count()}"
    )

    print(f"Time taken: {elapsed:.2f} seconds")

    print("========================================")


if __name__ == "__main__":

    run_ingestion()
