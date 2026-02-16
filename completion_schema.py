from pydantic import BaseModel


class GenericCompletionItem(BaseModel):
    prompt: str = ""
    feature_name: str = ""
    api_name: str = ""
    model_name: str = ""
    max_tokens: int = 10
    collection_name: str = ""

class ConnectionIdItem(BaseModel):
    user_name: str = ""

class autoCompleteItem(BaseModel):
    query: str = ""

class feedbackItem(BaseModel):
    query_id: str = ""
    feedback: bool = True

class NarrativeGenerationCompletionItem(BaseModel):
    sections_data: dict = ""
    feature_name: str = ""
    api_name: str = ""
    model_name: str = ""
    max_tokens: int = 10
    collection_name: str = ""
    file_name: str = ""

class CompletionServiceListAgentItem(BaseModel):
    input_data: list = []
    feature_name: str = ""
    api_name: str = ""
    model_name: str = ""
    max_tokens: int = 10
    collection_name: str = ""
    phoneNumber: int = 0
    customerName: str = 0

class SchemaListItem(BaseModel):
    input_data: list = [
    {"columnName": 'Loan_id', "example": ''},
    {"columnName": 'Gender', "example": 'M/F'},
    {"columnName": 'Marital status', "example": 'Married/Not Married'},
    {"columnName": 'Post Graduation', "example": 'Yes/No'}
  ]



class SpeechSummaryAgentItem(BaseModel):
    agent: list = []
    customer: list = []

  
class EmailResponseItem(BaseModel):
    mail_id: str = "1111"
    language: str = "en-US"

class LanguageResponseItem(BaseModel):
    mail_response: dict = {}
    language: str = "en-US"

class incidentManagementItem(BaseModel):
    description: str = ""

class fileNameItem(BaseModel):
    file_name: str = ""

class filteredListItem(BaseModel):
    input_data: list = [
      {
        "name": "CUSTOMER",
        "source_col": [
          "CUSTOMER_CODE",
          "SHORT_NAME",
          "ADDRESS"
        ]
      },
      {
        "name": "CUSTOMER_LEGAL_ID_GROUP",
        "source_col": [
          "CUSTOMER_CODE",
          "LEGAL_ID",
          "LEGAL_DOC_NAME",
          "LEGAL_HOLDER_NAME"
        ]
      }
    ]