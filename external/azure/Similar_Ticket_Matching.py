from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import AzureOpenAIEmbeddings
from genaicore import load_text_embeddings_azure_openai
FAISS_INDEX_PATH = "Final_faiss_index_store_ticket_data"  # Fixed FAISS vector store path

def retrieve_documents_from_faiss(query: str) -> list:
    # Load the Azure OpenAI embeddings model
    embedding_model = load_text_embeddings_azure_openai()
    new_vector_store = FAISS.load_local(
        FAISS_INDEX_PATH, embedding_model, allow_dangerous_deserialization=True
    )
    
    # Set up retriever with MMR search type
    retriever = new_vector_store.as_retriever(search_type="mmr")
    
    # Retrieve documents related to the query
    documents = retriever.invoke(query)
    
    # Convert documents into a simple list of dictionaries
    result = []
    
    # Add documents with individual metadata keys
    for doc in documents:
        result.append({
            'issue': doc.page_content,  # Use page content as 'issue'
            'file_path': doc.metadata.get('file_path', ''),
            'sheet_name': doc.metadata.get('sheet_name', ''),
            'Number': doc.metadata.get('Number', ''),
            'Created': doc.metadata.get('Created', ''),
            'Resolved': doc.metadata.get('Resolved', ''),
            'State': doc.metadata.get('State', ''),
            'Opened': doc.metadata.get('Opened', ''),
            'Category': doc.metadata.get('Category', ''),
            'Resolution': doc.metadata.get('Resolution', ''),
            'id': doc.metadata.get('id', '')
        })
    
    return result

# # Example usage
# query = "issue with scrolling mouse"
# result = retrieve_documents_from_faiss(query)
# print(result)
