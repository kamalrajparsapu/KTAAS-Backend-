from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory

from constants import DEFAULT_MAX_TOKENS, RESPONSE_DICT
from utils import (
    generate_uuid,
    tokens_length_from_string
)
from prompts.chat_prompt import code_documentation_prompt_template
from exceptions import GenaicoreComputeException

# # Confidentiality And Security Chain
# from chains.confidentiality_and_security import ConfidentialityAndSecurityChain
# safety_privacy = ConfidentialityAndSecurityChain(verbose=True)

def generate_code_documentation(input_text: str, max_tokens: int, chat_history: list, responsible_ai: bool = False):
    llm_model = None
    from genaicore import azure_gpt4_openai_text_chat_llm
    llm_model = azure_gpt4_openai_text_chat_llm
    # Create chat history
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
    chat_llm_chain  = ConversationChain(llm=llm_model, prompt=code_documentation_prompt_template, memory=memory, verbose=False)

    # if responsible_ai:
    #     chain = (
    #         safety_privacy 
    #         | {"input": (lambda x: x['output']), "chat_history": (lambda x: x['chat_history'])}
    #         | chat_llm_chain
    #     )
    #     llm_response = chain.invoke({"input": input_text, "chat_history":chat_history})
    #     response_dict["input_redacted"] = llm_response.get("input")
    #     response_dict["output_redacted"] = llm_response.get("response").strip()
    #     response_text = "<b>LLM Input:</b>  " + llm_response.get("input") + "\n"
    #     response_text += "<b>LLM Output:</b>\n" + llm_response.get("response").strip()
    # else:
    response_dict["input_redacted"] = ""
    llm_response = chat_llm_chain({"input":input_text, "chat_history": chat_history})
    response_text = llm_response.get("response").strip()
        
    # Form Response
    response_dict["id"] = generate_uuid()
    response_dict["input_text"] = input_text
    response_dict["response_text"] = response_text
    response_dict["prompt_tokens"] = tokens_length_from_string(code_documentation_prompt_template.format(input=input_text, chat_history=llm_response.get("chat_history")), token_model_name)
    response_dict["response_tokens"] = tokens_length_from_string(response_text, token_model_name)
    response_dict["total_tokens"] = (
        response_dict["prompt_tokens"] + response_dict["response_tokens"]
    )
    response_dict["model_role"] = "bot"
    response_dict["model_type"] = "Chat Model"
    #response_dict["chat_history"] = chat_history
    return response_dict