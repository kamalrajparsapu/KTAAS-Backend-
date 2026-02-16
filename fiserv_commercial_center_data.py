import os
import pathlib
import sys
import json
import subprocess

cwd = os.getcwd()
import os
import pathlib

# Adjust the parent level to an appropriate value
target_path = os.path.join(pathlib.Path(os.path.abspath(__file__)).parents[1], "genaicore")
sys.path.append(target_path)

# custom imports
from config import configs
from utils import get_file_paths_from_folder
from chromadb_1 import DocumentCollectionLoad, DocumentCollectionQuery
from genaicore import azure_gpt4_openai_text_chat_llm
from genaicore import azure_openai_text_embeddings_llm

# Path Declaration
collection_name = "IBM_DOCS"
external_path = os.path.join(cwd, "external_IBM")
static_dir = os.path.join(external_path, "static")
input_data_dir = os.path.join(static_dir,  "clients", collection_name)
base_vector_store_dir = os.path.join(external_path, "vector_store", "clients")
metadata_path = os.path.join(static_dir,  "clients", collection_name+"_metadata.json")

# vector DB creation
vector_db_persist_directory = os.path.join(base_vector_store_dir, collection_name)
document_load = DocumentCollectionLoad(vector_db_persist_directory, collection_name, azure_openai_text_embeddings_llm)

document_query = DocumentCollectionQuery(vector_db_persist_directory, collection_name, azure_openai_text_embeddings_llm,azure_gpt4_openai_text_chat_llm)

def extract_relative_path(path: str = "", start: str = os.getcwd()):
   return os.path.relpath(path, start) 

def load_data_to_vector_store():
    chunk_size = 256

    # read all the input files
    pdf_file_path_list = get_file_paths_from_folder(input_data_dir)
    pdf_file_path_list = [extract_relative_path(file_path, cwd) for file_path in pdf_file_path_list]
    print(pdf_file_path_list)

    # Check for exisitng file names in vector store
    current_file_names_list = document_load.get_current_file_names()
    print(current_file_names_list)
    

    # filter files which are present already
    filtered_file_name_list = list(set(pdf_file_path_list).difference(current_file_names_list))
    print("filtered_file_name_list_len", len(filtered_file_name_list))

    # store it to vector db
    for file_path in filtered_file_name_list:
        subprocess.run(["poetry", "run", "python", "batch\\load_vector_data.py", file_path, collection_name])
        

def query_vector_store():
    global document_query
    retriever = document_query.vector_db_multiple_retriever_chain(n=1,filter = {'source': "File Path"})
    query = "what is IBM"
    result = retriever({"query": query})
    # Check if the result is empty
    if result:
        print(f"Result: {result}")
    else:
        print("No results found for the query. Please check the filter or the query.")


if __name__ == "__main__":
    #generate_metadata(input_data_dir)
    # load_data_to_vector_store()
    query_vector_store()