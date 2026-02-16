
from langchain.document_loaders.base import BaseLoader
from langchain.docstore.document import Document
import os
from typing import List
from abc import ABC
import requests
import tempfile
from urllib.parse import urlparse
from traceback import format_exc
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
import officeextractor

# Custom imports
from azure_document_intelligence import AzureDocumentIntelligence
from validations import azure_document_intelligence_image_validate
from utils import get_file_paths_from_folder

azure_doc_obj = AzureDocumentIntelligence()

class DocxImageLoader(BaseLoader, ABC):
    """Load `DOCX` file using `docx2txt` and Extracts images.

    Defaults to check for local file, but if the file is a web path, it will download it
    to a temporary file, and use that, then clean up the temporary file after completion
    """
    def __init__(self, file_path: str, images_path: str):
        #print(images_path)
        """Initialize with file path."""
        self.file_path = file_path
        self.images_path = images_path
        if "~" in self.file_path:
            self.file_path = os.path.expanduser(self.file_path)

        # If the file is a web path, download it to a temporary file, and use that
        if not os.path.isfile(self.file_path) and self._is_valid_url(self.file_path):
            r = requests.get(self.file_path)

            if r.status_code != 200:
                raise ValueError(
                    "Check the url of your file; returned status code %s"
                    % r.status_code
                )

            self.web_path = self.file_path
            self.temp_file = tempfile.NamedTemporaryFile()
            self.temp_file.write(r.content)
            self.file_path = self.temp_file.name
        elif not os.path.isfile(self.file_path):
            raise ValueError("File path %s is not a valid file or url" % self.file_path)

     
    def __del__(self) -> None:
        if hasattr(self, "temp_file"):
            self.temp_file.close()
    

    def load(self) -> List[Document]:
        """Load given path as single page."""
        import docx2txt
        
        documents_list = []
        try:
            docx2txt.process(self.file_path, self.images_path)
            for image_name in os.listdir(self.images_path):
                try:
                    docs = azure_doc_obj.azure_load_document(os.path.join(self.images_path, image_name))
                    documents_list.append(
                        Document(
                            page_content=docs[0].page_content,
                            metadata={"source": self.file_path, "image_name": image_name},
                        )
                    )
                except Exception as e:
                    print(type(e).__name__, type(e).__name__)
            return documents_list
        except:
            print(format_exc())
            pass

    @staticmethod
    def _is_valid_url(url: str) -> bool:
        """Check if the url is valid."""
        parsed = urlparse(url)
        return bool(parsed.netloc) and bool(parsed.scheme)


def iter_picture_shapes(prs):
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                yield shape


class PptxImageLoader(BaseLoader, ABC):
    """Load `DOCX` file using `docx2txt` and Extracts images.

    Defaults to check for local file, but if the file is a web path, it will download it
    to a temporary file, and use that, then clean up the temporary file after completion
    """
    def __init__(self, file_path: str, images_path: str):
        #print(images_path)
        """Initialize with file path."""
        self.file_path = file_path
        self.images_path = images_path
        if "~" in self.file_path:
            self.file_path = os.path.expanduser(self.file_path)

        # If the file is a web path, download it to a temporary file, and use that
        if not os.path.isfile(self.file_path) and self._is_valid_url(self.file_path):
            r = requests.get(self.file_path)

            if r.status_code != 200:
                raise ValueError(
                    "Check the url of your file; returned status code %s"
                    % r.status_code
                )

            self.web_path = self.file_path
            self.temp_file = tempfile.NamedTemporaryFile()
            self.temp_file.write(r.content)
            self.file_path = self.temp_file.name
        elif not os.path.isfile(self.file_path):
            raise ValueError("File path %s is not a valid file or url" % self.file_path)

     
    def __del__(self) -> None:
        if hasattr(self, "temp_file"):
            self.temp_file.close()
    

    def load(self) -> List[Document]:
        """Load given path as single page."""

        
        documents_list = []
        try:
            count = 1
            for picture in iter_picture_shapes(Presentation(self.file_path)):
                image = picture.image
                count += 1
                # ---get image "file" contents---
                image_bytes = image.blob
                # ---make up a name for the file, e.g. 'image.jpg'---
                image_filename = os.path.join(self.images_path, 'image_'  +str(count) + "."+ image.ext)

                with open(image_filename, 'wb') as f:
                    f.write(image_bytes)

            for image_name in os.listdir(self.images_path):
                try:
                    temp_image_path = os.path.join(self.images_path, image_name)
                    is_valid, message = azure_document_intelligence_image_validate(temp_image_path)
                    if is_valid:
                        docs = azure_doc_obj.azure_load_document(temp_image_path)
                        documents_list.append(
                            Document(
                                page_content=docs[0].page_content,
                                metadata={"source": self.file_path, "image_name": image_name},
                            )
                        )
                    else:
                        print(image_name, message)
                except Exception as e:
                    print(type(e).__name__, type(e).__name__)
        except:
            print(format_exc())
            pass
        return documents_list

    @staticmethod
    def _is_valid_url(url: str) -> bool:
        """Check if the url is valid."""
        parsed = urlparse(url)
        return bool(parsed.netloc) and bool(parsed.scheme)


class XlsxImageLoader(BaseLoader, ABC):
    """Load `DOCX` file using `docx2txt` and Extracts images.

    Defaults to check for local file, but if the file is a web path, it will download it
    to a temporary file, and use that, then clean up the temporary file after completion
    """
    def __init__(self, file_path: str, images_path: str):
        #print(images_path)
        """Initialize with file path."""
        self.file_path = file_path
        self.images_path = images_path
        if "~" in self.file_path:
            self.file_path = os.path.expanduser(self.file_path)

        # If the file is a web path, download it to a temporary file, and use that
        if not os.path.isfile(self.file_path) and self._is_valid_url(self.file_path):
            r = requests.get(self.file_path)

            if r.status_code != 200:
                raise ValueError(
                    "Check the url of your file; returned status code %s"
                    % r.status_code
                )

            self.web_path = self.file_path
            self.temp_file = tempfile.NamedTemporaryFile()
            self.temp_file.write(r.content)
            self.file_path = self.temp_file.name
        elif not os.path.isfile(self.file_path):
            raise ValueError("File path %s is not a valid file or url" % self.file_path)

     
    def __del__(self) -> None:
        if hasattr(self, "temp_file"):
            self.temp_file.close()
    

    def load(self) -> List[Document]:
        """Load given path as single page."""

        
        documents_list = []
        try:
            officeextractor.extract(src=self.file_path, dest=self.images_path)
            for temp_image_path in get_file_paths_from_folder(self.images_path):
                try:
                    #print(temp_image_path)
                    image_name = os.path.basename(temp_image_path)
                    is_valid, message = azure_document_intelligence_image_validate(temp_image_path)
                    if is_valid:
                        docs = azure_doc_obj.azure_load_document(temp_image_path)
                        documents_list.append(
                            Document(
                                page_content=docs[0].page_content,
                                metadata={"source": self.file_path, "image_name": image_name},
                            )
                        )
                    else:
                        print(image_name, message)
                except Exception as e:
                    print(format_exc())
                    print(type(e).__name__)
        except:
            print(format_exc())
            pass
        return documents_list

    @staticmethod
    def _is_valid_url(url: str) -> bool:
        """Check if the url is valid."""
        parsed = urlparse(url)
        return bool(parsed.netloc) and bool(parsed.scheme)