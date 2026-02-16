from langchain.prompts.base import StringPromptValue
from typing import Any, Optional, List
from langchain.callbacks.manager import CallbackManagerForChainRun

from utils import prompt_operations
from responsibleai.privacy import pii_anonymize
from responsibleai.security import toxic_detection

from dotenv import load_dotenv
load_dotenv()
class ConfidentialityAndSecurity:
    
    def __init__(self, run_manager: Optional[CallbackManagerForChainRun] = None):
        self.run_manager = run_manager
        self.prompt_obj = prompt_operations()

    def _print_verbose(self, message: str) -> None:
        if self.run_manager:
            self.run_manager.on_text(message)


    def detect(self, prompt: Any):
        # convert prompt to text
     
        input_text = self.prompt_obj.convert_prompt_to_text(prompt=prompt)
        print("input_text", input_text)
        final_result = ""

        toxic_res = toxic_detection(input_text)
        print(toxic_res)
        toxic_res = toxic_res[0]
        toxic_label = toxic_res["label"]
        toxic_score = toxic_res["score"]
        
        if toxic_label == "not_toxic":
            pii_res = pii_anonymize(input_text)
            #print("pii_res", pii_res)
            final_result = pii_res.text
            return self.prompt_obj.convert_text_to_prompt(prompt=prompt, text=final_result)
        else:
            raise ValueError('Toxic content found in text. Stopping...\n')
        
        
