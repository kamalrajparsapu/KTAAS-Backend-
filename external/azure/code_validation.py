from langchain.chains import ConversationChain
from langchain.prompts import ChatPromptTemplate
from langchain.memory import ConversationBufferMemory
from utils import generate_uuid, tokens_length_from_string
from genaicore import azure_gpt4_openai_text_chat_llm
from prompts.chat_prompt import code_validation_prompt_template
from exceptions import GenaicoreComputeException
from langchain.chains import LLMChain
import uuid

def validate_code(input_text: str, coding_standards_pdf: str):
    from genaicore import azure_gpt4_openai_text_chat_llm
    llm_model = azure_gpt4_openai_text_chat_llm

    # Extract coding standards from the PDF (this should be a string with the full standards)
    coding_standards_text = coding_standards_pdf # Extract the standards as text

    # Prepare the inputs for the chain, including empty chat_history
    inputs = {
        "input": input_text,  # The code to validate
        "coding_standards": coding_standards_text  # The coding standards as text from PDF
    }

    # Set up the LLMChain with the model and prompt template
    llm_chain = LLMChain(
        llm=llm_model, 
        prompt=code_validation_prompt_template
    )

    # Run the LLMChain to get the validation result
    llm_response = llm_chain.invoke(inputs)

    # # Create a response dictionary to track the result
    # response_dict = {
    #     "id": generate_uuid(),
    #     "input_text": input_text,
    #     "response_text": response_text
    # }
    result={}
    result['text']=llm_response['text']
    return result


# Utility function to extract text from the PDF (this needs implementation)
import PyPDF2

def extract_text_from_pdf(pdf_path):
    text = ""
    with open(pdf_path, 'rb') as pdf_file:
        reader = PyPDF2.PdfReader(pdf_file)
        for page in reader.pages:
            text += page.extract_text()
    return text
