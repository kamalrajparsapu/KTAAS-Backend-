from code_error_category_generation import generate_error_category
from logger import log_init

log_init()
# Define the combined input text (API name + error message)
input_text = "API: prod-sfg-data-events-prc-api, Error_message: JMSCMQ0002: The method 'MQCMIT' failed. "
chat_history = []  # You can use an empty history or add relevant history if needed

def test_generate_error_category_azure():
    result = generate_error_category(
        input_text=input_text,  # Pass the combined input as api_name
        provider='azure',
        max_tokens=100,
        chat_history=chat_history,
        model_name='gpt-4-128K'
    )
    
    # Assertions to verify the result
    assert type(result) == dict  # Ensure the result is a dictionary
    assert "error_category" in result  # Check if 'error_category' is in the result
    assert len(result.get("response_text")) > 0  # Ensure that there's some response text
    assert "id" in result  # Check if the response contains an ID (could be UUID or similar)
    
    # You can print the result for debugging or viewing the output
    print(result.get("response_text"))

# Run the test
test_generate_error_category_azure()
