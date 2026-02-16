from langchain.callbacks.manager import (
    CallbackManagerForChainRun
)
from langchain.chains.base import Chain
from typing import Any, Dict, List, Optional

from responsibleai.confidentiality_and_security import ConfidentialityAndSecurity

class ConfidentialityAndSecurityChain(Chain):
    """A subclass of Chain, designed to apply moderation to LLMs."""

    output_key: str = "output" 
    input_key: str = "input"

    @property
    def input_keys(self) -> List[str]:
        """Will be whatever keys the prompt expects.

        :meta private:
        """
        return [self.input_key]
    
    @property
    def output_keys(self) -> List[str]:
        """Will always return text key.

        :meta private:
        """
        return [self.output_key]


    def _call(
        self,
        inputs: Dict[str, Any],
        run_manager: Optional[CallbackManagerForChainRun] = None,
    ) -> Dict[str, str]:
        if run_manager:
            run_manager.on_text("Running QuasarConfidentialityAndSecurityChain...\n")
        
        detect_obj = ConfidentialityAndSecurity()
        response = detect_obj.detect(prompt=inputs[self.input_keys[0]])
        return {self.output_key: response}
    
    @property
    def _chain_type(self) -> str:
        return "QuasarConfidentialityAndSecurityChain"