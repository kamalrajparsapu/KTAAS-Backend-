import os
import json
import pandas as pd
import re
from datetime import datetime
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

# Define the required columns
REQUIRED_COLUMNS = {"Number", "Created", "Resolved", "State", "Opened", "Category", "Description"}

# Define paths
JSON_TRACKER_FILE = "processed_files.json"
FAISS_INDEX_PATH = "Final_faiss_index_store_ticket_data"
from langchain.embeddings import AzureOpenAIEmbeddings
# Load OpenAI embeddings
def load_text_embeddings_azure_openai():
    global azure_openai_text_embeddings_llm
    model_name = "text-embedding-ada-002"
    azure_openai_text_embeddings_llm = AzureOpenAIEmbeddings(
        azure_deployment = 'embedding-deployment',
        model = model_name,
        azure_endpoint = 'https://finetuningservice.openai.azure.com/',
        openai_api_key = 'f0c2a2c79d18453aac012e3dc199d2e5' ,
        openai_api_type = "azure",
        chunk_size = 1
    )
    return azure_openai_text_embeddings_llm


# Load the Azure OpenAI embeddings model
embedding_model = load_text_embeddings_azure_openai()

def load_or_create_faiss_store():
    """Load FAISS store if it exists, otherwise create a new one."""
    if os.path.exists(FAISS_INDEX_PATH):
        print("[INFO] Loading existing FAISS store...")
        return FAISS.load_local(FAISS_INDEX_PATH, embedding_model, allow_dangerous_deserialization=True)
    else:
        print("[INFO] Creating new FAISS store...")
        return None

def update_json_tracker(file_path):
    """Check and update the processed file tracker."""
    if os.path.exists(JSON_TRACKER_FILE):
        with open(JSON_TRACKER_FILE, "r") as f:
            processed_files = json.load(f)
    else:
        processed_files = {}

    if file_path in processed_files:
        print(f"[INFO] File '{file_path}' already processed. Skipping...")
        return False

    processed_files[file_path] = {"date_of_inspection": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

    with open(JSON_TRACKER_FILE, "w") as f:
        json.dump(processed_files, f, indent=4)

    return True

def process_excel(file_path):
    """Process the Excel file and add its contents to the FAISS vector store."""
    if not update_json_tracker(file_path):
        return  # Skip if already processed

    # Load the Excel file
    xl = pd.ExcelFile(file_path)
    vector_store = load_or_create_faiss_store()
    records = []

    # Determine starting ID
    start_id = 0
    if vector_store:
        existing_doc_count = len(vector_store.index.ntotal)
        start_id = existing_doc_count

    for sheet_name in xl.sheet_names:
        print(f"[INFO] Processing sheet: {sheet_name}")
        df = xl.parse(sheet_name)

        # Skip sheet if required columns are missing
        if not REQUIRED_COLUMNS.issubset(df.columns):
            print(f"[WARNING] Sheet '{sheet_name}' is missing required columns. Skipping...")
            continue

        # Add default Resolution column if missing
        if "Resolution" not in df.columns:
            df["Resolution"] = "<Provided Resolution will display here>"

        # Convert rows into documents
        for idx, row in df.iterrows():
            metadata = {
                'file_path': file_path,  # Add file path
                'sheet_name': sheet_name,  # Add sheet name
                'Number': row['Number'],
                'Created': row['Created'],
                'Resolved': row['Resolved'],
                'State': row['State'],
                'Opened': row['Opened'],
                'Category': row['Category'],
                'Resolution': row['Resolution'],
                'id': start_id + idx
            }

            page_content = str(row['Description'])
            page_content = re.sub(r'\s+', ' ', page_content).replace('\n', ' ').replace('\r', '').strip()

            document = Document(page_content=page_content, metadata=metadata)
            records.append(document)

    # Update FAISS store
    if records:
        if vector_store:
            vector_store.add_documents(records)
        else:
            vector_store = FAISS.from_documents(records, embedding_model)

        # Save updated FAISS index
        vector_store.save_local(FAISS_INDEX_PATH)
        print(f"[INFO] FAISS store updated with {len(records)} new documents.")

    else:
        print("[INFO] No new records added.")

# Example usage
file_path = r""
process_excel(file_path)
