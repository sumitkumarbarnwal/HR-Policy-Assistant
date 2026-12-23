
from pathlib import Path
import re

from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader
)


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "policies"


# Extract version and effective date

def extract_metadata(doc):

    text = doc.page_content

    version_match = re.search(
        r"Version\s+([\d.]+)",
        text,
        re.IGNORECASE
    )

    date_match = re.search(
        r"Effective\s+(\d{1,2}\s+\w+\s+\d{4})",
        text,
        re.IGNORECASE
    )

    doc.metadata["version"] = (
        version_match.group(1) if version_match else None
    )

    doc.metadata["effective_date"] = (
        date_match.group(1) if date_match else None
    )

    return doc


# Add policy applicability metadata

def add_policy_metadata(doc):

    source = doc.metadata["source"]

    # Default values
    doc.metadata["office"] = ["Chennai", "Bengaluru"]
    doc.metadata["employee_type"] = ["permanent", "intern"]

    if source == "Leave_Policy_v1_2025.pdf":
        doc.metadata["office"] = None
        doc.metadata["employee_type"] = ["permanent"]

    return doc


# policy files load karne ke liye function 
def load_documents():

    documents = []

    if not DATA_DIR.exists():
        raise FileNotFoundError("Policies folder not found!")

    for file_path in DATA_DIR.rglob("*"):

        if not file_path.is_file():
            continue

        extension = file_path.suffix.lower()

        if extension == ".pdf":
            loader = PyPDFLoader(str(file_path))

        elif extension == ".docx":
            loader = Docx2txtLoader(str(file_path))

        elif extension in [".md", ".txt"]:
            loader = TextLoader(
                str(file_path),
                encoding="utf-8"
            )

        else:
            continue

        print("Loading:", file_path.name)

        docs = loader.load()

        for doc in docs:

            doc.metadata["source"] = file_path.name
            doc.metadata["doc_id"] = file_path.stem

            extract_metadata(doc)
            add_policy_metadata(doc)

        documents.extend(docs)

    # Inherit document-level metadata across pages meta data nikalne ke liye
    metadata_by_doc = {}

    for doc in documents:

        doc_id = doc.metadata["doc_id"]

        if doc_id not in metadata_by_doc:
            metadata_by_doc[doc_id] = {}

        for field in ["version", "effective_date"]:

            if doc.metadata.get(field):
                metadata_by_doc[doc_id][field] = doc.metadata[field]

    for doc in documents:

        doc_id = doc.metadata["doc_id"]

        for field in ["version", "effective_date"]:

            if not doc.metadata.get(field):
                doc.metadata[field] = metadata_by_doc[doc_id].get(field)

    return documents


if __name__ == "__main__":

    documents = load_documents()

    print("\nTotal documents/pages:", len(documents))

    for doc in documents:

        print("\nSource:", doc.metadata["source"])
        print("Page:", doc.metadata.get("page"))
        print("Version:", doc.metadata["version"])
        print("Effective date:", doc.metadata["effective_date"])
        print("Office:", doc.metadata["office"])
        print("Employee type:", doc.metadata["employee_type"])
        print("Content preview:", doc.page_content[:10000], "...")
        print("-" * 50)



