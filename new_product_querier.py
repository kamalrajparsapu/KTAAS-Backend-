import os
import pathlib
import sys
import json
import subprocess

cwd = os.getcwd()
sys.path.append(cwd)
target_path = os.path.join(pathlib.Path(os.path.abspath(__file__)).parents[1], "genaicore")
sys.path.append(target_path)
print(target_path)
import json
import re

def preprocess_string(input_string):
    """
    Preprocesses an LLM-generated string and converts it into a list of dictionaries
    with keys: 'file_path', 'page_number', and 'page_content'.
    """
    # Initialize a list to hold the final output
    final_list = []

    try:
        # Clean up input string to remove extra whitespaces/newlines
        cleaned_string = re.sub(r'\n+', ' ', input_string.strip())

        # Search for potential JSON-like structures within the string
        json_pattern = r'\{.*?\}'
        matches = re.findall(json_pattern, cleaned_string)

        for match in matches:
            try:
                # Convert the string portion to a dictionary
                dictionary = json.loads(match)

                # Normalize keys (ensure necessary keys exist)
                final_dict = {
                    "file_path": dictionary.get("file_path", ""),
                    "page_number": dictionary.get("page_number", ""),
                    "page_content": dictionary.get("page_content", "")
                }
                final_list.append(final_dict)

            except json.JSONDecodeError:
                # Handle invalid JSON segments gracefully
                print(f"Skipping invalid JSON segment: {match}")
    
    except Exception as e:
        print(f"Error processing string: {e}")

    return final_list

# Example Input
input_string = '''
[
    {"file_path": "How_To_IBM_Documentation.pdf", "page_number": "14", "page_content": "translation\nIBM Docs supports both human translation (HT) and auto-machine translation (MT). MT is the primary\nmethod of translating product documentation for IBM Docs. The Auto-MT process provides the best\ncombination of quality, speed, and automation to"}
]
'''




# custom imports
from config import configs
from utils import get_file_paths_from_folder
from chromadb_1 import DocumentCollectionLoad, DocumentCollectionQuery
from genaicore import azure_gpt4_openai_text_chat_llm
from genaicore import azure_openai_text_embeddings_llm
from utils import (
    generate_uuid,
    extract_relative_path
)
from traceback import format_exc

# Path Declaration
collection_name = "IBM_DOCS"
external_path = os.path.join(cwd, "external_IBM")
static_dir = os.path.join(external_path, "static")
input_data_dir = os.path.join(static_dir,  "clients", collection_name)
base_vector_store_dir = os.path.join(external_path, "vector_store", "clients")
metadata_path = os.path.join("IBM_metadata.json")

# vector DB creation
vector_db_persist_directory = os.path.join(base_vector_store_dir, collection_name)

document_query = DocumentCollectionQuery(vector_db_persist_directory, collection_name, azure_openai_text_embeddings_llm, azure_gpt4_openai_text_chat_llm)


template = """Answer the question as best as you can using the following tools: 

        {tools}

        Use the following format:

        Question: the input question you must answer
        Thought: comment on what you want to do next
        Action: the action to take, should be one of [{tool_names}]
        Action Input: the input to the action
        Observation: the result of the action
        ... (this Thought/Action/Action Input/Observation repeats maximum N times, use it until you are sure of the answer)
        Thought: I now know the final answer
        Final Answer: 
            - The response should be original, limited to 500 words, and written in English.
            - **Do not include any additional suggestions, external advice, or inferred information. Use only the data retrieved from the tools.**

        Begin!

        Question: {input}
{agent_scratchpad}"""
from genaicore import azure_gpt4_openai_text_chat_llm
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

# Define the function to extract the required information from the input data
def extract_source_data(input_data: str):
    llm_model = azure_gpt4_openai_text_chat_llm

    # Define the prompt template
    prompt_template = """
    You are given structured data about documents. 
    Extract the following information from each source document:

    - file_path: The file path of the document.
    - page_number: The page number of the document.
    - page_content: The content of the page.

    If any of the required fields (file_path, page_number, or page_content) are missing or cannot be found, return the message: 
    'No records are found related to the query. ' else follow below.

    Return **only** the unique list of dictionaries in this format, without any explanation or additional text:
    ["file_path": "file_path", "page_number": "page_number", "page_content": "page_content"]

    Input data:
    {input_data}
"""

    # Prepare the inputs for the chain, using the input_data provided
    inputs = {
        "input_data": input_data  # The raw input data as a string
    }

    # Set up the LLMChain with the model and prompt template
    llm_chain = LLMChain(
        llm=llm_model,
        prompt=PromptTemplate.from_template(prompt_template)
    )

    # Run the LLMChain to get the extracted source document details
    llm_response = llm_chain.invoke(inputs)

    # Extract and return the result from the LLM's response
    result = {}
    result['text'] = llm_response['text']
    return result
def merge_page_contents(data):
    # Dictionary to store merged content
    merged_data = {}

    # Loop through each dictionary in the list
    for entry in data:
        key = (entry['file_path'], entry['page_number'])
        if key not in merged_data:
            merged_data[key] = entry['page_content']
        else:
            merged_data[key] += ' ' + entry['page_content']

    # Convert back to list of dictionaries
    result = [{'file_path': k[0], 'page_number': k[1], 'page_content': v} for k, v in merged_data.items()]

    return result




def query_with_agent(query):
    from langchain.agents import (
        AgentExecutor,
        AgentOutputParser,
        LLMSingleActionAgent,
        Tool,
    )
    from retriever_schema import DocumentInput
    from custom_agent import ChatAutonoumousAgents

    with open(metadata_path) as f:
        files_info = json.load(f)

    # Agent code
    tools_list = []

    for file in files_info:
        tools_list.append(
            Tool(
                args_schema=DocumentInput,
                name = file["source_name"],
                description=f"useful when you want to answer questions about {file['description']}",
                func=document_query.vector_db_multiple_retriever_chain(n=2, filter = {'source': file["file_path"] }),
            )
        )
    print(tools_list)
    ### Agents ####
    all_agent_obj = ChatAutonoumousAgents(tools_list, template)
    all_agent =  all_agent_obj.create_agent(azure_gpt4_openai_text_chat_llm)
    all_chain = AgentExecutor.from_agent_and_tools(agent=all_agent, tools=tools_list, verbose=True, return_intermediate_steps=True, handle_parsing_errors="Check your output and make sure it conforms!",  max_iterations=10)
    result = all_chain(query)
    response_text = result.get("output")
    import re
    sources_list = []
    source_data_list = extract_source_data(str(result["intermediate_steps"]))

    # Form Response
    response_dict = {}
    response_dict["input_text"] = query
    response_dict["response_text"] = response_text
    response_dict["model_role"] = "bot"
    response_dict["model_type"] = "Chat Model"
    k=preprocess_string(source_data_list['text'])
    # response_dict["sources"] = k
    response_dict["sources"] = merge_page_contents(k)
    return response_dict



if __name__ == "__main__":
    query = "Auto machine translation"
    query_with_agent(query)
   