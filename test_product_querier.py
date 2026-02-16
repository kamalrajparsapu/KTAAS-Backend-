import pytest
from unittest import mock
import json
from product_querier import get_query_resolution, websocket_endpoint
from fastapi.testclient import TestClient
import datetime
import websocket_manger

# Mocked tools for agent selection
mock_tools = [{"tool_name": "tool1"}, {"tool_name": "tool2"}]
mock_pep_plus_tools = [{"tool_name": "pep_tool1"}, {"tool_name": "pep_tool2"}]
mock_comm_tools = [{"tool_name": "comm_tool1"}, {"tool_name": "comm_tool2"}]
mock_azure_gpt4_openai_text_chat_llm = mock.Mock()

# Test for `get_query_resolution`
@pytest.fixture
def mock_callbacks():
    with mock.patch("product_querier.get_openai_callback") as mock_cb:
        mock_cb.return_value.__enter__.return_value = mock.MagicMock(
            prompt_tokens=10,
            completion_tokens=20,
            total_tokens=30,
            total_cost=0.005
        )
        yield mock_cb

@pytest.fixture
def mock_socket_manager():
    with mock.patch("product_querier.websocket_manger") as mock_manager:
        yield mock_manager

@pytest.fixture
def mock_agent_executor():
    with mock.patch("product_querier.AgentExecutor") as mock_executor:
        yield mock_executor

def test_get_query_resolution_commercial_center_pep(mock_callbacks, mock_agent_executor):
    query = "What is the commercial center of PEP?"
    feature_name = "commercial_center_pep"
    provider_name = "azure"
    model_name = "gpt-4"
    max_token = 100

    # Mocking external methods
    mock_agent_executor.return_value = {"output": "Commercial center located at PEP."}
    
    response_dict = get_query_resolution(feature_name, provider_name, model_name, max_token, query)
    
    assert response_dict["response_text"] == "Commercial center located at PEP."
    assert response_dict["total_tokens"] == 30
    assert response_dict["total_cost"] == 0.005

def test_get_query_resolution_pep_plus(mock_callbacks, mock_agent_executor):
    query = "What is the PEP Plus value?"
    feature_name = "pep_plus"
    provider_name = "azure"
    model_name = "gpt-4"
    max_token = 100
    
    mock_agent_executor.return_value = {"output": "PEP Plus value is 42."}

    response_dict = get_query_resolution(feature_name, provider_name, model_name, max_token, query)
    
    assert response_dict["response_text"] == "PEP Plus value is 42."
    assert "sources" in response_dict
    assert response_dict["key_words"] == ""  # Adjust as per actual keyword extraction behavior

def test_get_query_resolution_other_feature(mock_callbacks, mock_agent_executor):
    query = "Tell me about commercial tools."
    feature_name = "other_feature"
    provider_name = "azure"
    model_name = "gpt-4"
    max_token = 100
    
    mock_agent_executor.return_value = {"output": "Information about commercial tools."}

    response_dict = get_query_resolution(feature_name, provider_name, model_name, max_token, query)
    
    assert response_dict["response_text"] == "Information about commercial tools."

def test_rate_limit(mock_callbacks):
    global request_count  # Assuming request_count is a global variable.
    request_count = 5  # Max count limit.
    query = "What is the commercial center?"
    feature_name = "commercial_center_pep"
    provider_name = "azure"
    model_name = "gpt-4"
    max_token = 100

    response_dict = get_query_resolution(feature_name, provider_name, model_name, max_token, query)
    
    assert response_dict["response_text"] == "Maximum request limit reached"

# Test for WebSocket endpoint
@pytest.fixture
def test_client():
    client = TestClient(websocket_endpoint)
    yield client

@pytest.mark.asyncio
async def test_websocket_connection(test_client, mock_socket_manager):
    room_id = "use_case_1234_5678"
    mock_socket_manager.add_user_to_room.return_value = None

    response = await test_client.websocket_connect(f"/use_case/1234/5678")
    assert response.status_code == 101  # WebSocket connection successful
    await test_client.send_text(json.dumps({
        "feature_name": "commercial_center_pep",
        "provider_name": "azure",
        "model_name": "gpt-4",
        "max_token": 100,
        "query": "What is the commercial center?"
    }))
    await test_client.receive_text()

    # Check if broadcasting works correctly
    mock_socket_manager.broadcast_to_room.assert_called_with(room_id, mock.ANY)
    
@pytest.mark.asyncio
async def test_websocket_disconnect(test_client, mock_socket_manager):
    room_id = "use_case_1234_5678"
    mock_socket_manager.remove_user_from_room.return_value = None
    
    # Simulate a WebSocket disconnect
    with mock.patch("product_querier.WebSocketDisconnect") as mock_disconnect:
        await test_client.websocket_disconnect()
        mock_socket_manager.remove_user_from_room.assert_called_with(room_id)

# Test WebSocket for specific message scenarios
@pytest.mark.asyncio
async def test_websocket_message_processing(test_client, mock_socket_manager):
    room_id = "use_case_1234_5678"
    
    # Mocking query and response
    mock_socket_manager.pubsub_client.get_chat_history.return_value = []
    mock_socket_manager.pubsub_client.push_chat_history.return_value = None

    # Simulate sending a query over WebSocket
    message_data = {
        "feature_name": "pep_plus",
        "provider_name": "azure",
        "model_name": "gpt-4",
        "max_token": 100,
        "query": "What is the PEP Plus value?"
    }
    await test_client.send_text(json.dumps(message_data))

    # Check if the correct response is processed
    mock_socket_manager.pubsub_client.push_chat_history.assert_called_once_with(room_id, mock.ANY)
    mock_socket_manager.broadcast_to_room.assert_called_with(room_id, mock.ANY)

