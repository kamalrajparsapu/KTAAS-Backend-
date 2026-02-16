import argparse
import os
import sys
from traceback import format_exc
import time
from langchain.memory import ConversationBufferMemory

def cmdline_args():
    parser = argparse.ArgumentParser(description="Parse arguments")
    parser.add_argument("ENVIRONMENT", type=str, default=sys.stdout, help="ENVIRONMENT")
    return parser.parse_args()

if __name__ == "__main__":
    try:
        if not os.getenv("ENVIRONMENT"):
            args = cmdline_args()
            os.environ["ENVIRONMENT"] = args.ENVIRONMENT
        from config import configs
        from exceptions import GenaicoreMethodException
        

        text1 = "Hey There! Are you online"
        text3 = "### Write a python function to extract and retun dates from give text string. \n The function should be able to identify different date formats and should be an optimal solution in terms of time complexity."
        provider = "azure"
        # model_name = "gpt-3"
        #model_name = "gpt-35-turbo-4K"
        #model_name = gpt-35-turbo-16K"
        #model_name = "gpt-4-8K"
        model_name = "gpt-4-32K"

        # provider = "google"
        # model_name = "google-palm-2-chat-4K"
        #model_name = "google-palm-2-chat-32K"
        #model_name = "google-palm-2-text-8K"
        #model_name = "google-palm-2-text-32K"

        #provider = "aws"
        #model_name = "aws-anthropic-claude2.1-200K"
        #model_name = "aws-anthropic-claude2-100K"
        #model_name = "aws-titan-express-8K"
        #model_name = "aws-llama-2-chat-13B-4K"
        #model_name = "aws-llama-2-chat-70B-4K"

        #provider = "offline"
        #model_name = "flant5"
        #model_name = "dolly-cpu"
        #model_name = "vicuna-cpu"
        #model_name = "gpt4all-cpu"


        print(provider, model_name)         
        # Chat assistant
        chat_history = []
        input_text = "Where is united states"

        
        from chat_completion import chat_completion
        from langchain.chains import ConversationChain

        """
        result = chat_completion(input_text=input_text, provider=provider, max_tokens=512, chat_history=chat_history, model_name=model_name, responsible_ai=False)
        chat_history.append({"input_text": result["input_text"], "response_text": result["response_text"]})
        print(result)
        result = chat_completion(input_text="Places here", provider=provider, max_tokens=512, chat_history=chat_history, model_name=model_name, responsible_ai=True)
        print(result)
        """

        """
        #chat_history = result.get("chat_history")
        #print("chat_history", chat_history)
        result = chat_completion("Places here",provider=provider, max_tokens=1024, chat_history=chat_history, model_name=model_name)
        """     
        
        """
        # Q A Text completion
        from genaicore.src.features.chat_completion import text_completion
        result = text_completion(text1, provider=provider, max_tokens=512, model_name=model_name)
        print(result)
        """
        
        """
        # Summary
        from genaicore.src.features.summarization import generate_text_summary
        result = generate_text_summary(text3, provider=provider, max_tokens=512, chat_history=[],model_name=model_name, responsible_ai=True)
        print(result)
        """

        """
        # Classification
        from genaicore.src.features.classification import generate_text_classification
        chat_history = []
        result = generate_text_classification(text3, provider=provider, max_tokens=512, chat_history=chat_history, model_name=model_name, responsible_ai=False)
        print(result)
        """

        """
        # Text tagst
        from genaicore.src.features.text_tagging import generate_text_tags
        chat_history = []
        result = generate_text_tags(text3, provider=provider, max_tokens=512, chat_history=chat_history, model_name=model_name, responsible_ai=False)
        print(result)
        """

        """
        # Confidentiality And Security Chain
        from genaicore.src.chains.confidentiality_and_security import ConfidentialityAndSecurityChain
        from genaicore import azure_gpt35turbo_4K_openai_text_chat_llm
        from langchain.prompts import ChatPromptTemplate

        safety_privacy = ConfidentialityAndSecurityChain(verbose=True)

        from langchain import PromptTemplate, LLMChain
        """
        #template = """{question}"""
        """
        prompt = PromptTemplate(template=template, input_variables=["question"])

        chat_template = ChatPromptTemplate.from_messages(
            [
                ("system", "You are a helpful AI bot"),
                ("human", "{question}"),
            ]
        )

        chain = (
            chat_template  
           | safety_privacy
           | {"input": (lambda x: x['output']) | azure_gpt35turbo_4K_openai_text_chat_llm } 
           | {"input": (lambda x: x['input'].content)} 
        )

        while(1):
            try:
                input_text = input("Enter question:")
                response = chain.invoke({"question": input_text})
                print(response)
            except ValueError:
                print("Input contains toxic content")
        """
    
        # from external.gcp.multi_model import pdf_document_chat_gs
        # chat_history = []
        # output = pdf_document_chat_gs("gs://cloud-samples-data/generative-ai/pdf/2403.05530.pdf", "Describe the image")
   
        # print(output)
        """ 
        chat_history.append(output)
        time.sleep(1)
        output = document_chat_gs("https://static.becn.com/insecure/plain/images/large/412704_default_hero.jpg", "what is the product name", chat_history)
        print(output.content)
        """
    
    except Exception as e:
        print(format_exc())
        raise GenaicoreMethodException(str(e))