from constants import RESPONSE_DICT

response_dict = RESPONSE_DICT.copy()

def validate_input_schema(feature_name: str, provider_name: str, model_name: str, max_token: int, query: str ):
    response_dict["input_text"] = query
    if feature_name == '':
        response_dict["response_text"] = "Please select the feature and Try again."
    elif feature_name != '' and provider_name == '':
        response_dict["response_text"] = "Please select the Provider and Try again."
    elif feature_name != '' and provider_name != '' and model_name == '':
        response_dict["response_text"] = "Please select the model name and Try again."
    elif feature_name != '' and provider_name != '' and model_name != '' and max_token == 0:
        response_dict["response_text"] = "Please set the max token and Try again."
    elif feature_name != '' and provider_name != '' and model_name != '' and max_token != 0 and query == "":
        response_dict["response_text"] = "Please ask the query and Try again."
    else:
        response_dict["response_text"] = ""
    return response_dict