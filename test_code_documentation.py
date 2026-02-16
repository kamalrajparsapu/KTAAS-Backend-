from external.azure.code_documentation import generate_code_documentation
from logger import log_init

log_init()

input_text = "ftp ${AS400}\n//login\nascii\nQUOTE SITE NAMEFMT 0 //so AS/400 paths can be used\nGET ${LIB}/${SRCF_NAME}.${MBR_NAME} ${FILE}"
def test_code_documentation_azure():
    chat_history = []
    result = generate_code_documentation(input_text, chat_history=chat_history, max_tokens=512, responsible_ai=False)
    assert type(result) == dict
    assert len(result.get("response_text")) > 0
    print(result.get("response_text"))
test_code_documentation_azure()
