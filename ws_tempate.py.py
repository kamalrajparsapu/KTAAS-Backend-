from fastapi import FastAPI, WebSocket, Depends, APIRouter
import json
import time
from traceback import format_exc

# Custon imports
from constants import DEFAULT_MAX_TOKENS, RESPONSE_DICT
from validation import validate_input_schema
from websocket_manger import WebSocketManager
from utils import (
    generate_uuid,
    extract_relative_path
)

# Declarations
router = APIRouter()
socket_manager = WebSocketManager()


def get_query_resolution(query):
    response_dict = RESPONSE_DICT.copy()
    source_data_list = {}
    key_word_result = ""
    response_text = ""
    try:
        time.sleep(int(query))
        response_text = query

    except Exception as e:
        print(format_exc())
        response_text = " I'm sorry, I'm having trouble responding. Could you please try asking your question again?"
    # Form Response
    response_dict["id"] = generate_uuid()
    response_dict["input_text"] = query
    response_dict["response_text"] = response_text
    response_dict["model_name"] = ""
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
    await socket_manager.add_user_to_room(room_id, websocket)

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
            
            if query == "clear_ws_history":
                # Clear a Redis list  
                socket_manager.pubsub_client.clear_history(room_id)
            else:
                # Validate the input schema
                response_dict = validate_input_schema(feature_name, provider_name, model_name, max_token, query)

                # Run the query
                if response_dict["response_text"] == "":
                    response_dict = get_query_resolution(query)
   
                socket_manager.pubsub_client.push_chat_history(room_id, response_dict)
                response_list =  socket_manager.pubsub_client.get_chat_history(room_id)
                # broadcast store Chat history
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
        
        