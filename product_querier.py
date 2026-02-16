# gcloud init
# gcloud auth application-default login
# gcloud config set project [product-querier-gc]
from fastapi import WebSocket, Depends, APIRouter, Response, status
import json
import os
from traceback import format_exc
from langchain.globals import set_llm_cache
from langchain.cache import InMemoryCache
set_llm_cache(InMemoryCache())
from langchain_community.callbacks import get_openai_callback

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
import datetime 
from traceback import format_exc
from completion_schema import ConnectionIdItem
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# Declarations
router = FastAPI()
socket_manager = WebSocketManager()
from fastapi import FastAPI
from product_querier import router  # Import the router from product_querier

origins = [
    "http://localhost",  # Add your allowed origins here
    "http://localhost:3000",
]

router.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# Path Declaration
cwd = os.getcwd()
collection_name = "IBM_DOCS"
external_path = os.path.join(cwd, "external_IBM")
static_dir = os.path.join(external_path, "static")
input_data_dir = os.path.join(static_dir,  "clients", collection_name)
base_vector_store_dir = os.path.join(external_path, "vector_store", "clients")
metadata_path = os.path.join("IBM_metadata.json")
tools = []
comm_tools = []

use_case_name = "product_querier"

@router.post("/" + use_case_name + "_connection_ids", responses={})
async def product_querier_connection_ids_function(
    response: Response,
    inputItem: ConnectionIdItem,
    #current_user: User = Depends(get_current_active_user)
):
    result =  {}
    try:
        await socket_manager.pub_sub_connect()
        user_name = inputItem.user_name
        connection_ids = socket_manager.pubsub_client.get_existing_connections_ids(user_name, use_case_name)
        response_dict = {"connection_ids": connection_ids, "chart_labels": ['pdf', 'docx', 'pptx', 'xlsx', 'mp4'], "chart_data": [71, 32, 8, 4, 2]}

        status_data = {
            "status": "Success",
            "status_code": status.HTTP_200_OK,
            "message": "No Exception",
            "data": response_dict,
        }
        response.status_code = status.HTTP_200_OK

    except Exception as e:
        result["response_text"] = "Unable to get resonse from the server"
        status_data = {
            "status": "Failed",
            "status_code": status.HTTP_200_OK,
            "message": "Data Not Available",
            "data": result,
        }
        print(format_exc())
        response.status_code = status.HTTP_200_OK
    return status_data

template = """You are an AI Assistant named IntelliChat. Dont use name Fiserv. Replace Fiserv with name IntelliChat. Answer the question as best as you can using the following tools: 

        {tools}

        Use the following format:

        Question: the input question you must answer
        Thought: comment on what you want to do next
        Action: the action to take, should be one of [{tool_names}]. 
        Action Input: the input to the action
        Observation: the result of the action
        ... (this Thought/Action/Action Input/Observation repeats maximum N times, use it until you are sure of the answer)
        Thought: I now know the final answer
        Final Answer: 
            - Detect the language of question. Frame the response in the same language as question.
            - if question is in different language other than above, then provide response as "Language not supported"
            - If you don't know the answer, please avoid answering based solely on your own understanding or information.
            - Provide answer with minimum 100 words with proper introduction, elborated explaination and conclusion .
            - Provide 2 follow-up questions end of this answer. 
            
            Examples:
                Question: what is Missouri?
                Answer:
                    - Missouri is a state in the United States.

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

comm_files_info = []
retriever_infos = []
# MetaData retrive
with open(metadata_path) as f:
    comm_files_info = json.load(f)

# Agent code
for file in comm_files_info:   
    retriever = document_query.vector_db_multiple_retriever(n=4, filter = {'source': file["file_path"] })
    # Wrap retrievers in a Tool
    tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=retriever.get_relevant_documents
        )
    )
    comm_tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=retriever.get_relevant_documents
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




video_files_info = []
retriever_infos = []

# # MetaData retrive
# with open(video_metadata_path) as f:
#     video_files_info = json.load(f)

# Tools

for file in video_files_info:   
    retriever = video_document_query.vector_db_multiple_retriever(n=4, filter = {'source': file["file_path"] })
    # Wrap retrievers in a Tool
    tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=retriever.get_relevant_documents
        )
    )
    comm_tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=retriever.get_relevant_documents
        )
    )

def get_comm_tools(query, ALL_TOOLS):
    global document_query
    retriever = document_query.vector_db_multiple_retriever(n=5,filter = {'source': "File Path"})
    docs = retriever.get_relevant_documents(query)
    doc_file_path_list = [os.path.basename(doc.metadata["source"]) for doc in docs]
    print(doc_file_path_list)

    # Applying the filter to ALL_TOOLS  
    filtered_tools = [tool for tool in ALL_TOOLS if tool.name in doc_file_path_list]

    # global video_document_query
    # retriever = video_document_query.vector_db_multiple_retriever(n=5)
    # docs = retriever.get_relevant_documents(query)
    # doc_file_path_list = [os.path.basename(doc.metadata["source"]) for doc in docs]
    # print(doc_file_path_list)

    # # Applying the filter to ALL_TOOLS  
    # video_filtered_tools = [tool for tool in ALL_TOOLS if tool.name in doc_file_path_list]

    # if len(video_filtered_tools) > 0:
    #     return filtered_tools + video_filtered_tools
    # else:
    return filtered_tools


### PEP+ set 1 ####
pep_plus_collection_name = "fiserv_pep_plus_data"
pep_plus_input_data_dir = os.path.join(static_dir,  "clients", pep_plus_collection_name)
pep_plus_metadata_path = os.path.join(static_dir,  "clients", pep_plus_collection_name+"_metadata.json")


# vector DB creation
pep_plus_vector_db_persist_directory = os.path.join(base_vector_store_dir, pep_plus_collection_name)

# Retriever declaration
pep_plus_document_query = DocumentCollectionQuery(pep_plus_vector_db_persist_directory, pep_plus_collection_name, azure_openai_text_embeddings_llm, azure_gpt4_openai_text_chat_llm)


pep_plus_files_info = []
retriever_infos = []
pep_plus_tools = []
# MetaData retrive
# with open(pep_plus_metadata_path) as f:
#     pep_plus_files_info = json.load(f)

# Tools
for file in pep_plus_files_info:
    retriever = pep_plus_document_query.vector_db_multiple_retriever(n=4, filter = {'source': file["file_path"] })
    # Wrap retrievers in a Tool
    tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=retriever.get_relevant_documents
        )
    )

    pep_plus_tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=retriever.get_relevant_documents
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

pep_plus_2_files_info = []
retriever_infos = []

# # MetaData retrive
# with open(pep_plus_set_2_metadata_path) as f:
#     pep_plus_2_files_info = json.load(f)

# Tools
for file in pep_plus_2_files_info:
    retriever = pep_plus_set_2_document_query.vector_db_multiple_retriever(n=4, filter = {'source': file["file_path"] })
    # Wrap retrievers in a Tool
    tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=retriever.get_relevant_documents
        )
    )

    pep_plus_tools.append(
        Tool(
            args_schema=DocumentInput,
            name = file["source_name"],
            description=f"useful when you want to answer questions about {file['description']}",
            func=retriever.get_relevant_documents
        )
    )


def get_pep_tools(query, ALL_TOOLS):
    global pep_plus_document_query
    retriever = pep_plus_document_query.vector_db_multiple_retriever(n=5)
    docs = retriever.get_relevant_documents(query)
    doc_file_path_list = [os.path.basename(doc.metadata["source"]) for doc in docs]
    print(doc_file_path_list)

    # Applying the filter to ALL_TOOLS  
    filtered_tools = [tool for tool in ALL_TOOLS if tool.name in doc_file_path_list]

    global pep_plus_set_2_document_query
    retriever = pep_plus_set_2_document_query.vector_db_multiple_retriever(n=5)
    docs = retriever.get_relevant_documents(query)
    doc_file_path_list = [os.path.basename(doc.metadata["source"]) for doc in docs]
    print(doc_file_path_list)

    # Applying the filter to ALL_TOOLS  
    video_filtered_tools = [tool for tool in ALL_TOOLS if tool.name in doc_file_path_list]

    if len(video_filtered_tools) > 0:
        return filtered_tools + video_filtered_tools
    else:
        return filtered_tools

def get_size_total_pages(file_name):
    files_info = comm_files_info + video_files_info + pep_plus_files_info + pep_plus_2_files_info
    for file_doc in files_info:
        if file_doc.get("source_name") == file_name:
            return file_doc

def get_all_tools(query, ALL_TOOLS):
    # Applying the filter to ALL_TOOLS  
    comm_tools = get_comm_tools(query, ALL_TOOLS)

    # pep_tools = get_pep_tools(query, ALL_TOOLS)

    # if len(pep_tools) > 0:
    #     return comm_tools + pep_tools
    # else:
    return comm_tools

request_count = 0  
max_count = 10000
def get_query_resolution(feature_name: str, provider_name: str, model_name: str, max_token: int, query: str, chat_history: list = []):
    response_dict = RESPONSE_DICT.copy()
    source_data_list = {}
    key_word_result = ""
    response_text = ""
    
    with get_openai_callback() as cb:
        global request_count
        if request_count < max_count:  
            try:
                if feature_name == "IBM":

                    with open(metadata_path) as f:
                        files_info = json.load(f)

                    # Agent code
                    selected_tools = []

                    for file in files_info:
                        selected_tools.append(
                            Tool(
                                args_schema=DocumentInput,
                                name = file["source_name"],
                                description=f"useful when you want to answer questions about {file['description']}",
                                func=document_query.vector_db_multiple_retriever_chain(n=2, filter = {'source': file["file_path"] }),
                            )
                        )
                    all_agent_obj = ChatAutonoumousAgents(selected_tools, template)
                    all_agent =  all_agent_obj.create_agent(azure_gpt4_openai_text_chat_llm)
                    all_chain = AgentExecutor.from_agent_and_tools(agent=all_agent, tools=selected_tools, verbose=True, return_intermediate_steps=True, handle_parsing_errors="Check your output and make sure it conforms!",  max_iterations=10)
                    result = all_chain(query)
                elif feature_name == "pep_plus":
                    ### Agents ####
                    selected_tools = [tool for tool in get_pep_tools(query, pep_plus_tools)]
                    if len(selected_tools) <=1 :
                        selected_tools.append(pep_plus_tools[0])
                    pep_plus_agent_obj = ChatAutonoumousAgents(selected_tools, template)
                    pep_plus_agent =  pep_plus_agent_obj.create_agent(azure_gpt4_openai_text_chat_llm)
                    pep_plus_chain = AgentExecutor.from_agent_and_tools(agent=pep_plus_agent, tools=selected_tools, verbose=True, return_intermediate_steps=True, handle_parsing_errors="Check your output and make sure it conforms!",  max_iterations=10)
                    result =  pep_plus_chain(query)
                else:
                    ### Agents ####
                    selected_tools = [tool for tool in get_comm_tools(query, comm_tools)]
                    if len(selected_tools) <=1 :
                        selected_tools.append(comm_tools[0])
                    agent_obj = ChatAutonoumousAgents(selected_tools, template)
                    agent =  agent_obj.create_agent(azure_gpt4_openai_text_chat_llm)
                    chain_comm = AgentExecutor.from_agent_and_tools(agent=agent, tools=selected_tools, verbose=True, return_intermediate_steps=True, handle_parsing_errors="Check your output and make sure it conforms!",  max_iterations=10)
                    result =  chain_comm(query)
                
                string = result["output"]
                pattern = re.compile(r"IBM", re.IGNORECASE)  
                response_text = pattern.sub("IntelliChat", string) 

                sources_list = []
                key_word_prompt = "extract keywords and only entity asked in following question. Dont add any extra information. give the output in spaces. "
                key_word_result = chat_completion(key_word_prompt + query, 100)["response_text"].replace("\n", "").replace(",", " ").strip()

                try:
                    for int_steps in result["intermediate_steps"]:
                        for doc in int_steps:
                            if type(doc) == list:
                                for source_doc in doc:
                                    source_dict = {"page_content": "", "file_path": "", "page_num": ""}
                                    string = source_doc.page_content
                                    pattern = re.compile(r"fiserv", re.IGNORECASE)  
                                    source_dict["page_content"] = pattern.sub("IntelliChat", string) 
                                    metadata_keys =  source_doc.metadata.keys()

                                    if "source" in metadata_keys:
                                        source_dict["file_path"] = source_doc.metadata["source"]

                                    if "page" in metadata_keys:
                                        if source_doc.metadata["page"] != '':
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

                    merged_data = {}
                    for item in sources_list:
                        if 'page_num' in item.keys() and item['page_num'] != '':
                            page_num = item['page_num']  
                            if page_num not in merged_data:  
                                merged_data[page_num] = {'page_content': '', 'file_path': item['file_path']}  
                            merged_data[page_num]['page_content'] += item['page_content'] + '\n'  
                    merged_data_list = [{'page_num': k, **v} for k, v in merged_data.items()]
                    for source in merged_data_list:
                        file_name = os.path.basename(source["file_path"])
                        size_page = get_size_total_pages(file_name)
                        if file_name not in source_data_list:
                            source_data_list[file_name] = {}
                            source_data_list[file_name]["data"] = []
                        source_data_list[file_name]["data"].append(source)
                        source_data_list[file_name]["total_pages"] = size_page["total_pages"]
                        source_data_list[file_name]["size"] = size_page["size"]
                except:
                    pass
                    print(format_exc())

            except Exception as e:
                print(format_exc())
                response_text = " I'm sorry, I'm having trouble responding. Could you please try asking your question again?"

            request_count += 1
            
        else:
            response_text = "Maximum request limit reached"

    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")  
    log_string = str(request_count) + " - " + current_time + " - " + query.replace("\n", " ")  + " - " + response_text.replace("\n", " ") + "\n"
    with open("app_logs.txt", "a") as log_file:  
        log_file.write(log_string)  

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


@router.websocket("/" + use_case_name+ "/{chat_id}/{user_id}")
async def websocket_endpoint(websocket: WebSocket, chat_id: int, user_id: str):
    response_dict = RESPONSE_DICT.copy()
    key_word_result = ""
    source_data_list = {}
    response_dict["sources"] = source_data_list
    response_dict["key_words"] = key_word_result
    room_id = use_case_name + "_" + str(chat_id) + "_" + str(user_id)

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
        
        