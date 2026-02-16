import base64
import json
import re
from genaicore import azure_gpt4_openai_text_chat_llm
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from prompts.text_prompt import Log_prompts
# Function to decode base64 log file content
def decode_base64_log(base64_string):
    decoded_bytes = base64.b64decode(base64_string)
    return decoded_bytes.decode("utf-8")

# Function to remove comments from JSON and clean it
def remove_json_comments(json_string):
    json_string_no_comments = re.sub(r'//.*', '', json_string)
    json_string_no_comments = re.sub(r',\s*}', '}', json_string_no_comments)
    json_string_no_comments = re.sub(r',\s*\]', ']', json_string_no_comments)
    return json_string_no_comments

# Main function to process log data
def loganalyzer(base64_log_string):
    # Step 1: Decode Base64 Log File
    log_text = decode_base64_log(base64_log_string)
    
    # Step 2: Get security and log analysis prompts
    secuirty_prompt , log_analysis_prompt = Log_prompts(log_text)
    
    # Initialize the LLM
    llm = azure_gpt4_openai_text_chat_llm
    
    # Step 3: Get LLM responses
    response_security = llm.predict(secuirty_prompt)
    response_log_analysis = llm.predict(log_analysis_prompt)
    
    # Step 4: Extract JSON from responses
    start_security = response_security.find('{')
    end_security = response_security.rfind('}') + 1
    json_string_security = response_security[start_security:end_security]

    start_log_analysis = response_log_analysis.find('{')
    end_log_analysis = response_log_analysis.rfind('}') + 1
    json_string_log_analysis = response_log_analysis[start_log_analysis:end_log_analysis]
    
    # Step 5: Clean and parse JSON
    json_string_security_clean = remove_json_comments(json_string_security)
    json_string_log_analysis_clean = remove_json_comments(json_string_log_analysis)

    data1 = json.loads(json_string_security_clean)
    data2 = json.loads(json_string_log_analysis_clean)

    return data1, data2

# # Example usage
# base64_log_string = "your_base64_encoded_log_here"
# security_data, log_analysis_data = loganalyzer(base64_log_string)

# print("Security Analysis:", security_data)
# print("Log Analysis:", log_analysis_data)
