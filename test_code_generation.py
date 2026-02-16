from external.azure.code_generation import generate_code
from logger import log_init
from constants import provider,model_name

log_init()

input_text = "Write a python function to extract and return dates from given text string. "
def test_generate_code_azure():
    chat_history = []
    result = generate_code(input_text, chat_history=chat_history, max_tokens=512, responsible_ai=False)
    assert type(result) == dict
    assert len(result.get("response_text")) > 0
    print(result.get("response_text"))
    print(type(result.get("response_text")))
test_generate_code_azure()