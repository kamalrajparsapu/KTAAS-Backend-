#from config import configs
import json
import os


#langchain.debug = True

from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
import constants
################ Azure Chat GPT 4 128K Open AI Langchain##################
azure_gpt4_openai_text_chat_llm = None
# llm = AzureChatOpenAI(,)
def load_text_chat_azure_gp4_openai(max_tokens=128):
    global azure_gpt4_openai_text_chat_llm
    azure_gpt4_openai_text_chat_llm = AzureChatOpenAI(
        
        azure_endpoint = constants.AZURE_OPEN_AI_ENDPOINT,
        openai_api_key=constants.AZURE_OPEN_AI_KEY,
        openai_api_type="azure",
        azure_deployment=constants.AZURE_GPT_4_DEPLOYMENT,
        api_version = constants.AZURE_GPT_4_VERSION,
        max_tokens=None
    )
    return azure_gpt4_openai_text_chat_llm


################ Azure Open AI Embeddings ##################
azure_openai_text_embeddings_llm = None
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



load_text_embeddings_azure_openai()



# if "gpt-4-128K" in models_list:
load_text_chat_azure_gp4_openai(1024)


# Load cognitive services
azure_document_intelligence_client = None
from azure_document_intelligence import AzureDocumentIntelligence
azure_document_intelligence_client = AzureDocumentIntelligence()

# Load Toxic detection model
# from transformers import pipeline
# os.environ["TRANSFORMERS_OFFLINE"] = "1"
# model_path = "citizenlab/distilbert-base-multilingual-cased-toxicity"
# toxicity_classifier = pipeline("text-classification", model=model_path, tokenizer=model_path)
azure_gpt4_openai_text_chat_llm





