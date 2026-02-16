from exceptions import GenaicoreComputeException
from constants import RESPONSE_DICT

# Send a completion call to generate error categories
def generate_error_category(
    input_text: str, provider: str, max_tokens=512, chat_history: list = [], model_name: str = "auto", responsible_ai=False
):
    """Acts as an AI assistant to categorize the error based on the API name and error message.

    Args:
        input_text (str): The combined API name and error message as a single string
        provider (str): The model provider name (e.g., azure)
        max_tokens (int): Maximum number of tokens to use in response (default 512)
        chat_history (list): The conversation history (default empty)
        model_name (str): The name of the model to use (default "auto")
        responsible_ai (bool): Whether to apply responsible AI measures (default False)

    Returns:
        dict: A dictionary containing the error category and related information
    """
    response_dict = RESPONSE_DICT.copy()
    if provider == "azure":
        from external.azure.code_error_category_generation import generate_error_category
        response_dict = generate_error_category(
            input_text, max_tokens, chat_history, model_name, responsible_ai
        )
    else:
        raise GenaicoreComputeException()
    return response_dict
