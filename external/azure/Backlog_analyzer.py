from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from genaicore import azure_gpt4_openai_text_chat_llm

def Backlog_analyzer_generate_outputs(data):
    from prompts.text_prompt import roadmap_prompt_template, talent_planning_prompt_template, talent_reskilling_prompt_template

    # Initialize PromptTemplate and LLMChain for each prompt
    roadmap_prompt = PromptTemplate(template=roadmap_prompt_template, input_variables=["data"])
    talent_planning_prompt = PromptTemplate(template=talent_planning_prompt_template, input_variables=["data"])
    talent_reskilling_prompt = PromptTemplate(template=talent_reskilling_prompt_template, input_variables=["data"])
    
    llm_chain_roadmap = LLMChain(prompt=roadmap_prompt, llm=azure_gpt4_openai_text_chat_llm)
    llm_chain_talent_planning = LLMChain(prompt=talent_planning_prompt, llm=azure_gpt4_openai_text_chat_llm)
    llm_chain_talent_reskilling = LLMChain(prompt=talent_reskilling_prompt, llm=azure_gpt4_openai_text_chat_llm)

    # Generate responses for each prompt
    roadmap_output = llm_chain_roadmap.run(data=data)
    talent_planning_output = llm_chain_talent_planning.run(data=data)
    talent_reskilling_output = llm_chain_talent_reskilling.run(data=data)

    # Return the responses in a dictionary
    return {
        "Product Roadmap": roadmap_output,
        "Talent Planning/ Sourcing": talent_planning_output,
        "Talent Reskilling": talent_reskilling_output,
    }