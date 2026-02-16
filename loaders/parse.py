from langchain.docstore.document import Document
import os
import uuid
from genaicore import azure_openai_text_embeddings_llm

def extract_relative_path(path: str = "", start: str = os.getcwd()):
   return os.path.relpath(path, start) 


documents_list = []
def parse_document(documents : list = []):


    for docs in documents:
        #print(docs.metadata.keys())

        meta_data_keys = docs.metadata.keys()
        print(meta_data_keys)

        file_path = ""
        file_name = ""
        file_type = ""
        page_number = ""
        sheet_name =""
        parent_id = ""
        image_name = ""
        text_as_html = ""
        start_seconds = 0
        end_seconds = 0

        if "source" in meta_data_keys:
            file_path = extract_relative_path(docs.metadata.get("source"))

        if "source" in meta_data_keys:
            file_name = docs.metadata.get("filename")

        if "filetype" in meta_data_keys:
            file_type = docs.metadata.get("filetype")

        if "page_number" in meta_data_keys:
            page_number = docs.metadata.get("page_number")

        if "page" in meta_data_keys: # for pdf with azure
            page_number = docs.metadata.get("page")

        if "page_name" in meta_data_keys: # for excel sheet name
            sheet_name = docs.metadata.get("page_name")

        if "parent_id" in meta_data_keys:
            parent_id = docs.metadata.get("parent_id")
        else:
            parent_id = str(uuid.uuid4())
            
        if "image_name" in meta_data_keys:
            image_name = docs.metadata.get("image_name")

        #if "text_as_html" in meta_data_keys:
        #   text_as_html = docs.metadata.get("text_as_html")

        if "start" in meta_data_keys:
            start_seconds = docs.metadata.get("start")

        if "end" in meta_data_keys:
            end_seconds = docs.metadata.get("end")

        documents_list.append(
            Document(
                page_content=docs.page_content,
                metadata={
                    "source" : file_path,
                    "file_name" : file_name,
                    "file_type" : file_type,
                    "page_number" : page_number,
                    "sheet_name": sheet_name,
                    "parent_id" : parent_id,
                    "image_name": image_name,
                    "text_as_html": text_as_html,
                    "start_seconds": start_seconds,
                    "end_seconds": end_seconds
                    }
                )
            )

    return documents_list

