from fastapi import WebSocket, Depends, APIRouter
import json
import os
from traceback import format_exc
from langchain.globals import set_llm_cache
from langchain.cache import InMemoryCache
set_llm_cache(InMemoryCache())

from langchain.callbacks import get_openai_callback

# Custon imports
from constants import RESPONSE_DICT
from validation import validate_input_schema
from websocket_manger import WebSocketManager
from utils import (
    generate_uuid,
    extract_relative_path
)
from custom_agent import ChatAutonoumousAgents
from langchain.agents import Tool, AgentExecutor
from retriever_schema import DocumentInput
from external.azure.text_completion import chat_completion
from chromadb_1 import DocumentCollectionQuery
from genaicore import  azure_gpt4_openai_text_chat_llm
from genaicore import azure_openai_text_embeddings_llm
import re

# Declarations
router = APIRouter()
socket_manager = WebSocketManager()

# Path Declaration
cwd = os.getcwd()
collection_name = "IBM_DOCS"
external_path = os.path.join(cwd, "external_IBM")
static_dir = os.path.join(external_path, "static")
input_data_dir = os.path.join(static_dir,  "clients", collection_name)
base_vector_store_dir = os.path.join(external_path, "vector_store", "clients")
metadata_path = os.path.join("IBM_metadata.json")
tools = []

template = """You are an AI Assistant named IntelliChat. Dont use name Fiserv. Replace Fiserv with name IntelliChat. Answer the question as best as you can using the following tools: 

        {tools}

        Use the following format:

        Question: the input question you must answer
        Thought: comment on what you want to do next
        Action: the action to take, exactly one element of [{tool_names}]. Consider maximum of 3 sutiable tools.
        Action Input: the input to the action
        Observation: the result of the action
        ... (this Thought/Action/Action Input/Observation repeats maximum N times, use it until you are sure of the answer)
        Thought: I now know the final answer
        Final Answer: 
            - If you don't know the answer, Dont answer from your own knowledge base.
            - Present answer in HTML using the <table> format. Ensure to incorporate <th> and <td> elements with a cell spacing of 10px, solid border 1px and font size of 12px for clarity. Each column should be in bold and rows within the table should be distinctly labeled with bold formatting for easy comprehension. 
            - If a table format is not suitable, present the information in a list format with a minimum of five bullet points to make the information easier to understand.
            - The response should be original, limited to 500 words, and written in English.
            - Provide minimum 3 follow-up questions end of this answer. 
            
            Examples:
                Question: what is Missouri?
                Answer:
                    - Missouri is a state in the United States and its abbreviation is MO.

                Other Queries: 
                    - Is accidents covered in Medical policy

        Begin!

        Question: {input}
{agent_scratchpad}"""

### Commecial Center Documents ####
# vector DB creation
vector_db_persist_directory = os.path.join(base_vector_store_dir, collection_name)

# Retriever declaration
document_query = DocumentCollectionQuery(vector_db_persist_directory, collection_name, azure_openai_text_embeddings_llm, azure_gpt4_openai_text_chat_llm)

files_info = []
retriever_infos = []
# MetaData retrive
with open(metadata_path) as f:
    files_info = json.load(f)

# Agent code
for file in files_info:   

    # Wrap retrievers in a Tool
    tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=document_query.vector_db_multiple_retriever_chain(n=2, filter = {'source': extract_relative_path(file["file_path"]) }),
        )
    )


### Video Documents ####
video_collection_name = "fiserv_video_data"
video_input_data_dir = os.path.join(static_dir,  "clients", video_collection_name)
video_metadata_path = os.path.join(static_dir,  "clients", video_collection_name+"_metadata.json")

# vector DB creation
video_vector_db_persist_directory = os.path.join(base_vector_store_dir, video_collection_name)

# Retriever declaration
video_document_query = DocumentCollectionQuery(video_vector_db_persist_directory, video_collection_name, azure_openai_text_embeddings_llm, azure_gpt4_openai_text_chat_llm)

files_info = []
retriever_infos = []

# # MetaData retrive
# with open(video_metadata_path) as f:
#     files_info = json.load(f)

# Tools
for file in files_info:   

    # Wrap retrievers in a Tool
    tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=video_document_query.vector_db_multiple_retriever_chain(n=2, filter = {'source': extract_relative_path(file["file_path"]) }),
        )
    )

### Agents ####
agent_obj = ChatAutonoumousAgents(tools, template)
agent =  agent_obj.create_agent(azure_gpt4_openai_text_chat_llm)
chain_comm = AgentExecutor.from_agent_and_tools(agent=agent, tools=tools, verbose=True, return_intermediate_steps=True, handle_parsing_errors="Check your output and make sure it conforms!",  max_iterations=10)

### PEP+ set 1 ####
pep_plus_collection_name = "fiserv_pep_plus_data"
pep_plus_input_data_dir = os.path.join(static_dir,  "clients", pep_plus_collection_name)
pep_plus_metadata_path = os.path.join(static_dir,  "clients", pep_plus_collection_name+"_metadata.json")


# vector DB creation
pep_plus_vector_db_persist_directory = os.path.join(base_vector_store_dir, pep_plus_collection_name)

# Retriever declaration
pep_plus_document_query = DocumentCollectionQuery(pep_plus_vector_db_persist_directory, pep_plus_collection_name, azure_openai_text_embeddings_llm, azure_gpt4_openai_text_chat_llm)


files_info = []
retriever_infos = []
pep_plus_tools = []
# # MetaData retrive
# with open(pep_plus_metadata_path) as f:
#     files_info = json.load(f)



# Tools
for file in files_info:
    # Wrap retrievers in a Tool
    tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=pep_plus_document_query.vector_db_multiple_retriever_chain(n=2, filter = {'source': extract_relative_path(file["file_path"]) }),
        )
    )

    pep_plus_tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=pep_plus_document_query.vector_db_multiple_retriever_chain(n=2, filter = {'source': extract_relative_path(file["file_path"]) }),
        )
    )

### PEP+ set 2 ####
pep_plus_set_2_collection_name = "fiserv_pep_plus_set_2_data"
pep_plus_set_2_input_data_dir = os.path.join(static_dir,  "clients", pep_plus_set_2_collection_name)
pep_plus_set_2_metadata_path = os.path.join(static_dir,  "clients", pep_plus_set_2_collection_name+"_metadata.json")


# vector DB creation
pep_plus_set_2_vector_db_persist_directory = os.path.join(base_vector_store_dir, pep_plus_set_2_collection_name)

# Retriever declaration
pep_plus_set_2_document_query = DocumentCollectionQuery(pep_plus_set_2_vector_db_persist_directory, pep_plus_set_2_collection_name, azure_openai_text_embeddings_llm, azure_gpt4_openai_text_chat_llm)

files_info = []
retriever_infos = []

# # MetaData retrive
# with open(pep_plus_set_2_metadata_path) as f:
#     files_info = json.load(f)

# Tools
for file in files_info:
    # Wrap retrievers in a Tool
    tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=pep_plus_set_2_document_query.vector_db_multiple_retriever_chain(n=1, filter = {'source': extract_relative_path(file["file_path"]) }),
        )
    )

    pep_plus_tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=pep_plus_document_query.vector_db_multiple_retriever_chain(n=2, filter = {'source': extract_relative_path(file["file_path"]) }),
        )
    )


### Agents ####
pep_plus_agent_obj = ChatAutonoumousAgents(pep_plus_tools, template)
pep_plus_agent =  pep_plus_agent_obj.create_agent(azure_gpt4_openai_text_chat_llm)
pep_plus_chain = AgentExecutor.from_agent_and_tools(agent=pep_plus_agent, tools=pep_plus_tools, verbose=True, return_intermediate_steps=True, handle_parsing_errors="Check your output and make sure it conforms!",  max_iterations=10)


### Agents ####
all_agent_obj = ChatAutonoumousAgents(tools, template)
all_agent =  all_agent_obj.create_agent(azure_gpt4_openai_text_chat_llm)
all_chain = AgentExecutor.from_agent_and_tools(agent=all_agent, tools=tools, verbose=True, return_intermediate_steps=True, handle_parsing_errors="Check your output and make sure it conforms!",  max_iterations=10)

def get_query_resolution(feature_name: str, provider_name: str, model_name: str, max_token: int, query: str, chat_history: list = []):
    response_dict = RESPONSE_DICT.copy()
    source_data_list = {}
    key_word_result = ""
    response_text = ""
    with get_openai_callback() as cb:
        try:
            if feature_name == "commercial_center_pep":
                result = all_chain(query)
            elif feature_name == "pep_plus":
                result =  pep_plus_chain(query)
            else:
                result =  chain_comm(query)
            
            #response_text = result["output"].lower().replace("fiserv", "IntelliChat")
            
            string = result["output"]
            pattern = re.compile(r"fiserv", re.IGNORECASE)  
            response_text = pattern.sub("IntelliChat", string) 



            sources_list = []
            key_word_prompt = "extract keywords and only entity asked in following question. Dont add any extra information. give the output in spaces. "
            key_word_result = chat_completion(key_word_prompt + query , "azure", 100)["response_text"].replace("\n", "").replace(",", " ").strip()

            try:
                if("intermediate_steps" in result.keys()):
                    
                    for int_steps in result.get("intermediate_steps"):
                    
                        source_docs = int_steps[-1]['source_documents']
                        for source_doc in source_docs:
                            source_dict = {"page_content": "", "file_path": "", "page_num": ""}
                            #source_dict["page_content"] = source_doc.page_content.replace("fiserv", "IntelliChat")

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
                pass

        except Exception as e:
            print(format_exc())
            response_text = " I'm sorry, I'm having trouble responding. Could you please try asking your question again?"
    # Form Response
    response_dict["id"] = generate_uuid()
    response_dict["input_text"] = query
    response_dict["response_text"] = response_text
    response_dict["prompt_tokens"] = cb.prompt_tokens
    response_dict["response_tokens"] = cb.completion_tokens
    response_dict["total_tokens"] = cb.total_tokens
    response_dict["total_cost"] = cb.total_cost
    response_dict["model_name"] = model_name
    response_dict["model_role"] = "bot"
    response_dict["model_type"] = "Chat Model"
    response_dict["sources"] = source_data_list
    response_dict["key_words"] = key_word_result
    return response_dict


@router.websocket("/commercial_center_product_querier/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    response_dict = RESPONSE_DICT.copy()
    key_word_result = ""
    source_data_list = {}
    response_dict["sources"] = source_data_list
    response_dict["key_words"] = key_word_result
    room_id = "commercial_center_product_querier" + str(user_id)

    # Connect to ws 
    await socket_manager.add_user_to_room(room_id, websocket)

    # Send chat history if available
    response_list =  socket_manager.pubsub_client.get_chat_history(room_id)
    if len(response_list) > 0:
        await socket_manager.broadcast_to_room(room_id, json.dumps(response_list))

    try:
        while True:
            rx_data = json.loads(await websocket.receive_text())
            feature_name = rx_data["feature_name"]
            provider_name = rx_data["provider_name"]
            model_name = rx_data["model_name"]
            max_token = rx_data["max_token"]
            query = rx_data["query"]
            response_dict["input_text"] = query

            print("feature_name", feature_name)
            
            if query == "clear_ws_history":
                # Clear a Redis list  
                socket_manager.pubsub_client.clear_history(room_id)
            else:
                # Validate the input schema
                response_dict = validate_input_schema(feature_name, provider_name, model_name, max_token, query)

                # Run the query
                response_list =  socket_manager.pubsub_client.get_chat_history(room_id)
                if response_dict["response_text"] == "":
                    response_dict = get_query_resolution(feature_name, provider_name, model_name, max_token, query, response_list)
   
                # Broadcast store Chat history
                socket_manager.pubsub_client.push_chat_history(room_id, response_dict)
                response_list.append(response_dict)
                await socket_manager.broadcast_to_room(room_id, json.dumps(response_list))

    except Exception as e:
        if type(e).__name__ == "WebSocketDisconnect":
            await socket_manager.remove_user_from_room(room_id, websocket)
        else:
            print(format_exc())
            response_dict["sources"] = source_data_list
            response_dict["key_words"] = key_word_result
            response_dict["response_text"] = " I'm sorry, I'm having trouble responding. Could you please try asking your question again?"
            socket_manager.pubsub_client.push_chat_history(room_id, response_dict)
            response_list =  socket_manager.pubsub_client.get_chat_history(room_id)
            await socket_manager.broadcast_to_room(room_id, json.dumps(response_list))
        
        