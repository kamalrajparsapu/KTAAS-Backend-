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

document_load = DocumentCollectionLoad(vector_db_persist_directory, collection_name, azure_openai_text_embeddings_llm)

document_query = DocumentCollectionQuery(vector_db_persist_directory, collection_name, azure_openai_text_embeddings_llm, azure_gpt4_openai_text_chat_llm)


def query_vector_store(query):
    print("query_vector_store")
    global document_query
    retriever = document_query.vector_db_multiple_retriever(n=1,filter = {'source': "File Path"})
    result = retriever.get_relevant_documents(query)
    print(result)
    return result

def get_prime(n: int) -> str:
    return str(n)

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

        Begin!

        Question: {input}
{agent_scratchpad}"""

def get_tools(query, ALL_TOOLS):
    global document_query

    retriever = document_query.vector_db_multiple_retriever(n=2,filter = {'source': "File Path"})
    docs = retriever.get_relevant_documents(query)
    doc_file_path_list = [os.path.basename(doc.metadata["source"]) for doc in docs]
    print(doc_file_path_list)

    # Applying the filter to ALL_TOOLS  
    filtered_tools = [tool for tool in ALL_TOOLS if tool.name in doc_file_path_list]
    return filtered_tools

def query_with_agent_filter(query):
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
        retriever = document_query.vector_db_multiple_retriever(n=5, filter = {'source': file["file_path"] })
        tools_list.append(
            Tool(
                args_schema=DocumentInput,
                name = file["source_name"],
                description=f"useful when you want to answer questions about {file['description']}",
                func=document_query.vector_db_multiple_retriever_chain(n=5, filter = {'source': os.path.join(cwd, file["file_path"]) })
                # func=retriever.get_relevant_documents
            )
        )
    print(tools_list)
    selected_tools = [tool for tool in get_tools(query, tools_list)]
    if len(selected_tools):
        selected_tools.append(tools_list[0])

    
    ### Agents ####
    all_agent_obj = ChatAutonoumousAgents(selected_tools, template)
    all_agent =  all_agent_obj.create_agent(azure_gpt4_openai_text_chat_llm)
    all_chain = AgentExecutor.from_agent_and_tools(agent=all_agent, tools=selected_tools, verbose=True, return_intermediate_steps=True, handle_parsing_errors="Check your output and make sure it conforms!",  max_iterations=10)

    result = all_chain(query)
    print(result)
    response_text = result.get("output")
    import re
    sources_list = []
    source_data_list = {}

    try:
        if("intermediate_steps" in result.keys()):
            
            for int_steps in result.get("intermediate_steps"):
            
                source_docs = int_steps[-1]
                for source_doc in source_docs:
                    source_dict = {"page_content": "", "file_path": "", "page_num": ""}
                    string = source_doc.page_content
                    pattern = re.compile(r"fiserv", re.IGNORECASE)  
                    source_dict["page_content"] = pattern.sub("IntelliChat", string) 

                    metadata_keys =  source_doc.metadata.keys()

                    if "source" in metadata_keys:
                        source_dict["file_path"] = source_doc.metadata["source"]
                    
                    if "page" in metadata_keys:
                        source_dict["page_num"] = int(source_doc.metadata["page"]) + 1

                    elif "page_number" in metadata_keys:
                        if source_doc.metadata["page_number"] != '':
                            source_dict["page_num"] = int(source_doc.metadata["page_number"]) 

                    if "start_seconds" in metadata_keys and "end_seconds" in metadata_keys and source_dict["file_path"].endswith(".mp4"):
                        if source_doc.metadata["page_number"] == '' and source_doc.metadata["end_seconds"] != 0:
                            source_dict["page_num"] = str(format(int(source_doc.metadata["start_seconds"])/60, '.1f')) + " : " + str(format(int(source_doc.metadata["end_seconds"])/60, '.1f'))

                    if "text_as_html" in metadata_keys:
                        source_dict["source_html"] = source_doc.metadata["text_as_html"]
                        
                    sources_list.append(source_dict)
            sources_list_unique = [
                    dictionary for index, dictionary in enumerate(sources_list)
                    if dictionary not in sources_list[index + 1:]
                ]

            for source in sources_list_unique:
                file_name = os.path.basename(source["file_path"])
                if file_name not in source_data_list:
                    source_data_list[file_name] = []
                    source_data_list.get(file_name).append(source)
                else:
                    source_data_list.get(file_name).append(source)
    except:
        print(format_exc())


    # Form Response
    response_dict = {}
    response_dict["input_text"] = query
    response_dict["response_text"] = response_text

    response_dict["model_role"] = "bot"
    response_dict["model_type"] = "Chat Model"
    response_dict["sources"] = source_data_list
    print(response_dict)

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
    print(result)
    response_text = result.get("output")
    import re
    sources_list = []
    source_data_list = {}

    try:
        if("intermediate_steps" in result.keys()):
            
            for int_steps in result.get("intermediate_steps"):
            
                source_docs = int_steps[-1]
                for source_doc in source_docs:
                    source_dict = {"page_content": "", "file_path": "", "page_num": ""}
                    string = source_doc.page_content
                    pattern = re.compile(r"IBM", re.IGNORECASE)  
                    source_dict["page_content"] = pattern.sub("IntelliChat", string) 

                    metadata_keys =  source_doc.metadata.keys()

                    if "source" in metadata_keys:
                        source_dict["file_path"] = source_doc.metadata["source"]
                    
                    if "page" in metadata_keys:
                        source_dict["page_num"] = int(source_doc.metadata["page"]) + 1

                    elif "page_number" in metadata_keys:
                        if source_doc.metadata["page_number"] != '':
                            source_dict["page_num"] = int(source_doc.metadata["page_number"]) 

                    if "start_seconds" in metadata_keys and "end_seconds" in metadata_keys and source_dict["file_path"].endswith(".mp4"):
                        if source_doc.metadata["page_number"] == '' and source_doc.metadata["end_seconds"] != 0:
                            source_dict["page_num"] = str(format(int(source_doc.metadata["start_seconds"])/60, '.1f')) + " : " + str(format(int(source_doc.metadata["end_seconds"])/60, '.1f'))

                    if "text_as_html" in metadata_keys:
                        source_dict["source_html"] = source_doc.metadata["text_as_html"]
                        
                    sources_list.append(source_dict)
            sources_list_unique = [
                    dictionary for index, dictionary in enumerate(sources_list)
                    if dictionary not in sources_list[index + 1:]
                ]

            for source in sources_list_unique:
                file_name = os.path.basename(source["file_path"])
                if file_name not in source_data_list:
                    source_data_list[file_name] = []
                    source_data_list.get(file_name).append(source)
                else:
                    source_data_list.get(file_name).append(source)
    except:
        print(format_exc())


    # Form Response
    response_dict = {}
    response_dict["input_text"] = query
    response_dict["response_text"] = response_text

    response_dict["model_role"] = "bot"
    response_dict["model_type"] = "Chat Model"
    response_dict["sources"] = source_data_list
    print(response_dict['response_text'])



if __name__ == "__main__":
    query = "How to unpack pdx files"
    # query_with_agent_filter(query)
    query_with_agent(query)
    # query_vector_store(query)