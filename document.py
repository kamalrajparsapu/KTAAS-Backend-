from langchain_community.document_loaders import PyPDFLoader, UnstructuredPowerPointLoader, UnstructuredExcelLoader, UnstructuredWordDocumentLoader, JSONLoader, TextLoader, UnstructuredXMLLoader
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain.docstore.document import Document
import tempfile
import os
from traceback import format_exc
import pandas as pd
import subprocess

# Custom imports
from utils import get_file_extension

from loaders.Image import DocxImageLoader, PptxImageLoader, XlsxImageLoader
from loaders.parse import parse_document
from loaders.Video import extract_audio_from_video
from loaders.Audio import convert_mp3_to_wav
from speech_to_text import google_speech_to_text

from genaicore import azure_document_intelligence_client

cwd = os.getcwd()

def local_pdf_loader(file_path):
    documents_list = []
    print("using open source")
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    for docs in documents:
        documents_list.append(
            Document(
                page_content=docs.page_content,
                metadata={
                    "source" : docs.metadata.get("source"),
                    "page_number" : docs.metadata.get("page") + 1,
                }
            )
        )
    return parse_document(documents_list)

def load_document(file_path : str = "", open_source : bool = True ) -> list:
    print("file_path", os.path.basename(file_path))
    """  
    Loads a PowerPoint, XLSX, Word, JSON, MD, Text, PDF document and returns a list of documents.  
  
    Args:  
        file_path (str): The path to the document.  
  
    Returns:  
        list: A list of documents loaded from the document.  
  
    Example:  
        >>> load_document("path/to/document.pptx")  
    """ 

    extension = get_file_extension(file_path.lower())
    if extension == ".pptx":
        # Extract text frpm PPT
        loader = UnstructuredPowerPointLoader(file_path, mode="paged", strategy="fast", infer_table_structure=True)
        documents = loader.load()

        # Extract Images and text from it
        temp_dir = tempfile.TemporaryDirectory()
        image_object = PptxImageLoader(file_path, temp_dir.name)
        image_documents = image_object.load()
        temp_dir.cleanup()

        if image_documents:
            return parse_document(documents+image_documents)
        else:
            return parse_document(documents)
        
    if extension == ".ppt":
        try:
            temp_dir = os.path.join(cwd, os.path.dirname(file_path))
            full_file_path = os.path.join(cwd, file_path)
            temp_dir_path = os.path.join(temp_dir, os.path.basename(file_path)+"x")
            subprocess.run(['soffice', '--headless', '--convert-to', 'pptx', file_path, '--outdir', temp_dir])  
            if os.path.exists(temp_dir_path):
                os.remove(full_file_path)
                print("Pptx conversion Success")
                return load_document(temp_dir_path)
            else:
                print("Pptx conversion Failed")
                return []
        except:
            print("Pptx conversion Failed: Extracting without images")
            return []
        
    elif extension == ".xlsx":
        # Extract text per sheet
        loader = UnstructuredExcelLoader(file_path, mode="elements")
        documents = loader.load()

        # Extract Images and text from it
        temp_dir = tempfile.TemporaryDirectory()
        image_object = XlsxImageLoader(file_path, temp_dir.name)
        image_documents = image_object.load()
        temp_dir.cleanup()

        if image_documents:
            return parse_document(documents+image_documents)
        else:
            return parse_document(documents)
    
    elif extension == ".xls":
        try:
            temp_dir = os.path.join(cwd, os.path.dirname(file_path))
            full_file_path = os.path.join(cwd, file_path)
            temp_dir_path = os.path.join(temp_dir, os.path.basename(file_path)+"x")
            subprocess.run(['soffice', '--headless', '--convert-to', 'xlsx', full_file_path, '--outdir', temp_dir])  
            if os.path.exists(temp_dir_path):
                os.remove(full_file_path)
                print("Xlsx conversion Success")
                return load_document(temp_dir_path)
            else:
                print("Xlsx conversion Failed")
                return []
        except:
            print("Xlsx conversion Failed")
            print(format_exc())
 
    elif extension == ".csv":
        # Extract text per sheet
        loader = CSVLoader(file_path, mode="elements")
        documents = loader.load()
        return parse_document(documents)

    elif extension == ".docx" :
        # Extract text frpm PPT
        loader = UnstructuredWordDocumentLoader(file_path, mode="paged", strategy="fast", infer_table_structure=True, include_page_breaks=True)
        documents = loader.load()

        # Extract Images and text from it
        temp_dir = tempfile.TemporaryDirectory()
        image_object = DocxImageLoader(file_path, temp_dir.name)
        image_documents = image_object.load()
        temp_dir.cleanup()
        
        if image_documents:
            return parse_document(documents+image_documents)
        else:
            return parse_document(documents)
        
    elif extension == ".doc" :
        try:
            temp_dir = os.path.join(cwd, os.path.dirname(file_path))

            full_file_path = os.path.join(cwd, file_path)

            temp_dir_path = os.path.join(temp_dir, os.path.basename(file_path)+"x")
            subprocess.run(['soffice', '--headless', '--convert-to', 'docx', full_file_path, '--outdir', temp_dir]) 
            if os.path.exists(temp_dir_path):
                os.remove(full_file_path)
                print("Docx conversion Success")
                return load_document(temp_dir_path)
            else:
                print("Docx conversion Failed")
                return []
        except:
            print("Docx conversion Failed")
            print(format_exc())

    elif extension == ".pdf":
        try:
            
            if open_source:
                return local_pdf_loader(file_path)
                """
                loader = UnstructuredPDFLoader(file_path, mode="paged", strategy="fast", infer_table_structure=True, include_page_breaks=True)
                documents = loader.load()
                return documents
                """
            else:
                documents = azure_document_intelligence_client.azure_load_document(file_path)
                return parse_document(documents)
        except:
            print(format_exc())
            print("Azure document Intelligence Failed, Trying with open source")
            return local_pdf_loader(file_path)

    elif extension == ".png" or extension == ".jpeg":
        documents = azure_document_intelligence_client.azure_load_document(file_path)
        return parse_document(documents)

    elif extension == ".mp4":
        # Extract Images and text from it
        temp_dir = tempfile.TemporaryDirectory()
        documents_list = []
        temp_dir_path = os.path.join(temp_dir.name, os.path.basename(file_path).replace(".mp4", ".mp3"))
        temp_dir_path_wav = os.path.join(temp_dir.name, os.path.basename(file_path).replace(".mp4", ".wav"))
        extract_audio_from_video(file_path, temp_dir_path)
        convert_mp3_to_wav(temp_dir_path, temp_dir_path_wav)
        response = google_speech_to_text(temp_dir_path_wav, "en-US")
        for result in response:
            documents_list.append(
                Document(
                    page_content=result.page_content,
                    metadata={
                        "source" : file_path,
                        "start": result.metadata.get("start"),
                        "end": result.metadata.get("end")
                        }
                    )
                )
        return parse_document(documents_list)

    elif extension == ".json":
        loader = JSONLoader(
            file_path=file_path,
            jq_schema='.messages[].content',
            text_content=False)
        documents = loader.load()
        return documents
    elif extension == ".txt" or extension == ".md":
        loader = TextLoader(file_path)
        documents = loader.load()
        return parse_document(documents)
    elif extension == ".xml":
        loader = UnstructuredXMLLoader(file_path)
        documents = loader.load()
        return documents

    else:
        return []