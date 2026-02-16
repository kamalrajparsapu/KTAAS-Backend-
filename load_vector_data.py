import os
import pathlib
import sys
from traceback import format_exc
import json 
cwd = os.getcwd()
target_path = os.path.join(pathlib.Path(os.path.abspath(__file__)).parents[1], "refactor_code_ai")
sys.path.append(target_path)

# Custom imports
from genaicore import azure_openai_text_embeddings_llm
from chromadb_1 import DocumentCollectionLoad
from external.azure.text_completion import chat_completion

external_path = os.path.join(cwd, "external_IBM")
base_vector_store_dir = os.path.join(external_path, "vector_store", "clients")
file_path = sys.argv[1]
collection_name = sys.argv[2]
metadata_path = sys.argv[3]
chunk_size = 256

def generate_metadata(documents, metadata_path):
    if not os.path.exists(metadata_path):
        with open(metadata_path, "w") as outfile:
            json.dump([], outfile)
    

    with open(metadata_path) as f:
        metadata_files = json.load(f)
    
    current_files_list = []
    for file_meta in metadata_files:
        current_files_list.append(file_meta.get("source_name"))
    print("current_metadata_len", len(current_files_list))

    if os.path.basename(documents[0][0].metadata.get("source")) not in current_files_list:
        file_path = documents[0][0].metadata.get("source")
        file_name = os.path.basename(file_path) 
        file_meta_data = {"source_name": "", "description": "", "file_path": ""}
        file_meta_data["source_name"] = file_name
        file_meta_data["file_path"] = file_path
        document_text = "Provide highlighted description for the document with important keywords in 2 lines in English: "

        for doc in documents[0]:
            document_text = document_text + doc.page_content
        summary_result = chat_completion(input_text=document_text[0:6000])
        description = summary_result.get("response_text").strip()
        file_meta_data["description"] = description
        metadata_files.append(file_meta_data)
        
    with open(metadata_path, "w") as outfile:
        json.dump(metadata_files, outfile)
    print("metadata_files len", len(metadata_files))

try:
    # vector DB creation/load
    vector_db_persist_directory = os.path.join(base_vector_store_dir, collection_name)
    document_load = DocumentCollectionLoad(vector_db_persist_directory, collection_name, azure_openai_text_embeddings_llm)

    # Load documents
    docs = document_load.load_documents([file_path])
    if metadata_path:
        generate_metadata(docs, metadata_path)
    print("docs", docs)
     # Store documents
    vector_database = document_load.create_vector_store(docs=docs, chunk_size=chunk_size)
    print("Success:", file_path)
except:
    print("Failed:", file_path, str(format_exc()))