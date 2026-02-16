from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory
from constants import RESPONSE_DICT
from utils import generate_uuid, tokens_length_from_string
from prompts.chat_prompt import error_category_prompt_template
from exceptions import GenaicoreComputeException


def generate_error_category(input_text: str, max_tokens: int, chat_history: list, model_name: str, responsible_ai: bool = False):
    """Generates error category based on a combined input (API name + error message).
    
    Args:
        input_text (str): The combined API name and error message in a single string.
        max_tokens (int): The maximum number of tokens.
        chat_history (list): The conversation history.
        model_name (str): The model name to use.
        responsible_ai (bool): Whether responsible AI measures should be applied.

    Returns:
        dict: A dictionary containing the error category and metadata.
    """
    llm_model = None
    if model_name == "auto" or model_name == "gpt-4-128K":
        from genaicore import azure_gpt4_openai_text_chat_llm
        llm_model = azure_gpt4_openai_text_chat_llm
    else:
        raise GenaicoreComputeException()

    # Create chat history memory
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
    for history in chat_history[-5:]:
        if history.get("input_redacted"):
            memory.save_context({"input": history.get("input_redacted")}, {"output": history.get("output_redacted")})
        else:
            memory.save_context({"input": history.get("input_text")}, {"output": history.get("response_text")})
    memory.load_memory_variables({})

    token_model_name = "cl100k_base"

    response_dict = RESPONSE_DICT.copy()

    # LLM Chain
    chat_llm_chain = ConversationChain(llm=llm_model, prompt=error_category_prompt_template, memory=memory, verbose=False)

    response_dict["input_redacted"] = ""
    llm_response = chat_llm_chain({"input": input_text, "chat_history": chat_history})
    response_text = llm_response.get("response").strip()

    # Form Response
    response_dict["id"] = generate_uuid()
    response_dict["input_text"] = input_text
    response_dict["response_text"] = response_text
    response_dict["prompt_tokens"] = tokens_length_from_string(error_category_prompt_template.format(input=input_text, chat_history=llm_response.get("chat_history")), token_model_name)
    response_dict["response_tokens"] = tokens_length_from_string(response_text, token_model_name)
    response_dict["total_tokens"] = (
        response_dict["prompt_tokens"] + response_dict["response_tokens"]
    )
    response_dict["model_name"] = model_name
    response_dict["model_role"] = "bot"
    response_dict["model_type"] = "Chat Model"

    return response_dict
