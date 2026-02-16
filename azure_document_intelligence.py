from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
from langchain.document_loaders.pdf import DocumentIntelligenceLoader

from constants import AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT, AZURE_DOCUMENT_INTELLIGENCE_KEY


class AzureDocumentIntelligence:
    azure_document_intelligence_client = None
    def __init__(self) -> None:
        self.azure_document_intelligence_client = DocumentAnalysisClient(
            endpoint=AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT, credential=AzureKeyCredential(AZURE_DOCUMENT_INTELLIGENCE_KEY)
        )


    def azure_load_document(self, file_path: str):
        loader = DocumentIntelligenceLoader(
            file_path, client = self.azure_document_intelligence_client, model="prebuilt-read"
        )  # e.g. prebuilt-document
        documents = loader.load()
        return documents
