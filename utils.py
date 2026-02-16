import uuid
import os
import json
import tiktoken
import pathlib
from langchain.prompts.base import StringPromptValue
from langchain.prompts.chat import ChatPromptValue
from langchain.schema import AIMessage, HumanMessage
from typing import Any, Optional, List


def tokens_length_from_string(string: str, encoding_name: str) -> int:
    """Returns the number of tokens in a text string."""
    encoding = tiktoken.get_encoding(encoding_name)
    str_encoding = encoding.encode(string)
    #print([encoding.decode_single_token_bytes(token) for token in str_encoding])
    num_tokens = len(str_encoding)
    return num_tokens


def generate_uuid():
    """Returns UUID string"""
    return str(uuid.uuid4())

  
def get_file_paths_from_folder(directory):  
    """  
    Recursively retrieves all file paths from a folder.  
  
    Args:  
        directory (str): The path to the folder.  
  
    Returns:  
        list: A list of file paths.  
  
    """ 
    file_paths = []  
  
    for root, directories, files in os.walk(directory): 
        for filename in files:  
            filepath = os.path.join(root, filename)  
            file_paths.append(filepath)  
    return file_paths


def get_file_extension(file_path : str) -> str :
    """ function to return the file extension """
    file_extension = pathlib.Path(file_path).suffix
    return file_extension

def extract_relative_path(path: str = "", start: str = os.getcwd()):
   return os.path.relpath(path, start) 

class prompt_operations:
    def convert_prompt_to_text(self, prompt: Any) -> str:
        input_text = str()

        if isinstance(prompt, StringPromptValue):
            input_text = prompt.text
        elif isinstance(prompt, str):
            input_text = prompt
        elif isinstance(prompt, ChatPromptValue):
            message = prompt.messages[-1]
            self.chat_message_index = len(prompt.messages) - 1
            if isinstance(message, HumanMessage):
                input_text = message.content

            if isinstance(message, AIMessage):
                input_text = message.content
        else:
            raise ValueError(
                f"Invalid input type {type(input)}. "
                "Must be a PromptValue, str, or list of BaseMessages."
            )
        return input_text

    def convert_text_to_prompt(self, prompt: Any, text: str) -> Any:
        if isinstance(prompt, StringPromptValue):
            return StringPromptValue(text=text)
        elif isinstance(prompt, str):
            return text
        elif isinstance(prompt, ChatPromptValue):
            messages = prompt.messages
            message = messages[self.chat_message_index]

            if isinstance(message, HumanMessage):
                messages[self.chat_message_index] = HumanMessage(
                    content=text,
                    example=message.example,
                    additional_kwargs=message.additional_kwargs,
                )
            if isinstance(message, AIMessage):
                messages[self.chat_message_index] = AIMessage(
                    content=text,
                    example=message.example,
                    additional_kwargs=message.additional_kwargs,
                )
            return ChatPromptValue(messages=messages)
        else:
            raise ValueError(
                f"Invalid input type {type(input)}. "
                "Must be a PromptValue, str, or list of BaseMessages."
            )
