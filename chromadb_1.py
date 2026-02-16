
from langchain.text_splitter import RecursiveCharacterTextSplitter, CharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from multi_source_retrieval import MultiRetrievalQAChain
from langchain.docstore.document import Document
import chromadb
import chromadb.config
# Custom imports
from document import load_document
from azure_document_intelligence import AzureDocumentIntelligence
from traceback import format_exc

azure_doc_obj = AzureDocumentIntelligence()

class DocumentCollectionLoad():
    vector_db =  None
    embedding_model = None

    def __init__(self, persist_directory, collection_name, embedding_model) -> None:
        self.embedding_model = embedding_model
        self.vector_db = self.read_vector_store(persist_directory, collection_name)

    def read_vector_store(self, persist_directory, collection_name):
        read_vector_db = Chroma(collection_name=collection_name, persist_directory=persist_directory, embedding_function = self.embedding_model)
        return read_vector_db

    def get_current_file_names(self):
        file_names_list = []
        vector_db = self.vector_db
        for source in vector_db._collection.get()["metadatas"]:
            if not source["source"] in file_names_list:
                file_names_list.append(source["source"])
        return file_names_list

    def load_documents(self, file_path_list) -> list:
        docs = []
        for file_path in file_path_list:
            documents = load_document(file_path=file_path)
            docs.append(documents)
        return docs

    def load_scanned_documents(self, file_path_list) -> list:
        docs = []
        for file_path in file_path_list:
            documents = azure_doc_obj.azure_load_document(file_path = file_path)
            docs.append(documents)
        return docs

    def create_vector_store(self, docs, chunk_size):
        from genaicore import azure_openai_text_embeddings_llm
        vector_db = self.vector_db
        for doc in docs:
            #document = list(filter(lambda x: {str(k): str(v) if not isinstance(v, str) else v for k, v in x.metadata.items()}, doc))  
            document = []
            for element in doc:
                document.append(Document(
                    page_content=element.page_content,
                    metadata = {k: str(v) if not isinstance(v, str) else v for k, v in element.metadata.items()}  
                )
                )
            #text_splitter = CharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=0)
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size = chunk_size,
                chunk_overlap  = 0,
                separators=[" ", ",", "\n"]
            )
            try:
                texts = text_splitter.split_documents(document)
                for text in texts:
                    vector_db.add_documents([text], 
                    embedding=azure_openai_text_embeddings_llm)
            except Exception as e:
                print(format_exc())
                print("Exception", e)
        vector_db.persist()
        return vector_db


class DocumentCollectionQuery():
    vector_db = None
    embedding_model = None
    llm_model = None

    def __init__(self, persist_directory : str = "", collection_name: str = None, embedding_model = None, llm_model = None) -> None:
        self.embedding_model = embedding_model
        self.llm_model = llm_model
        self.vector_db = self.read_vector_store(persist_directory, collection_name)

    def read_vector_store(self, persist_directory, collection_name):
        read_vector_db = Chroma(collection_name=collection_name, persist_directory=persist_directory, embedding_function=self.embedding_model)
        return read_vector_db

    def vector_db_multiple_retriever(self, n: int = 1, filter : dict= {}):
        vector_db = self.vector_db
        retriever = vector_db.as_retriever(search_kwargs={"k": n, 'filter': filter}, return_source_documents=True)
        return retriever
    
    def vector_db_multiple_retriever_similarity(self, n: int = 1, filter : dict= {}):
        vector_db = self.vector_db
        retriever = vector_db.as_retriever(search_type="similarity_score_threshold", search_kwargs={"k": n, 'filter': filter, 'score_threshold': 0.8}, return_source_documents=True)
        return retriever

    def vector_db_multiple_retriever_chain(self, n: int = 1, filter : dict= {}):
        retriever = self.vector_db_multiple_retriever(n,filter)
        qa = RetrievalQA.from_chain_type(llm=self.llm_model, chain_type="refine", retriever=retriever, return_source_documents=True)
        return qa

    def multi_vector_db_collection_retriever(self, retriever_infos):
        qa = MultiRetrievalQAChain.from_retrievers(self.llm_model, retriever_infos, verbose=True)
        return qa