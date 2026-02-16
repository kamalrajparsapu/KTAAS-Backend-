# app.py
# uvicorn app:app --host 0.0.0.0 --port 8000 --reload
from doctest import master
from fastapi import FastAPI, HTTPException,Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import uuid
import base64
from io import BytesIO
from new_product_querier import query_with_agent
from typing import Dict, Any
from external.azure.SLA_report_fun import process_file_and_generate_base64_sla
from external.azure.Ticket_distribution_fun import process_file_and_generate_base64_dis
from external.azure.Ticket_Analyzer_AUS import ticket_analyzer_AUS
from external.azure.Ticket_Analyzer_EU import ticket_analyzer_EU
from external.azure.Ticket_Analyzer_USA import ticket_analyzer_USA
from external.azure.Ticket_Analyzer_master import ticket_analyzer_master
from external.azure.code_validation import validate_code
from external.azure.video_documentation import generate_video_documentation
from external.azure.code_documentation_pdf import generate_and_return_base64_doc
from external.azure.Backlog_analyzer import Backlog_analyzer_generate_outputs
from external.azure.video_documentation_video_audio import generate_documentation_from_base64_video
from external.azure.code_quality import code_quality
from external.azure.code_generation import generate_code  # Import the function for code generation
from external.azure.code_documentation import generate_code_documentation  # Import the function for code documentation
from logger import log_init
import json

# Initialize FastAPI app
app = FastAPI()

# Initialize logging
log_init()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this to allow specific origins
    allow_credentials=True,
    allow_methods=["*"],  # Adjust this to allow specific methods
    allow_headers=["Content-Type", "Authorization"],
)

# Define the Request Model for both code generation and documentation
class RequestData(BaseModel):
    input_text: str
    max_tokens: int
    chat_history: List[dict]
    responsible_ai: bool = False

# Define the Response Model
class ResponseData(BaseModel):
    id: str
    input_text: str
    response_text: str
    prompt_tokens: int
    response_tokens: int
    total_tokens: int
    model_role: str
    model_type: str
    input_redacted: str = ""
    output_redacted: str = ""

# Define the API endpoint to generate code
@app.post("/generate_code/", response_model=ResponseData)
async def generate_code_api(data: RequestData):
    # Call the external function to generate code
    result = generate_code(
        data.input_text, 
        chat_history=data.chat_history, 
        max_tokens=data.max_tokens, 
        responsible_ai=data.responsible_ai
    )
    
    # If the result is not in the expected format, raise an HTTP exception
    if not isinstance(result, dict):
        raise HTTPException(status_code=500, detail="Error generating code")
    
    return result

# Define the API endpoint to generate code documentation
@app.post("/generate_code_documentation/", response_model=ResponseData)
async def generate_code_documentation_api(data: RequestData):
    # Call the external function to generate code documentation
    result = generate_code_documentation(
        data.input_text, 
        chat_history=data.chat_history, 
        max_tokens=data.max_tokens, 
        responsible_ai=data.responsible_ai
    )
    
    # If the result is not in the expected format, raise an HTTP exception
    if not isinstance(result, dict):
        raise HTTPException(status_code=500, detail="Error generating code documentation")
    
    return result
# Define the API endpoint to generate code documentation
@app.post("/code_quality/", response_model=ResponseData)
async def code_quality_api(data: RequestData):
    # Call the external function to generate code documentation
    result = code_quality(
        data.input_text, 
        chat_history=data.chat_history, 
        max_tokens=data.max_tokens, 
        responsible_ai=data.responsible_ai
    )
    
    # If the result is not in the expected format, raise an HTTP exception
    if not isinstance(result, dict):
        raise HTTPException(status_code=500, detail="Error generating code documentation")
    
    return result
# Define the Request Model for product query
class ProductQueryRequest(BaseModel):
    query: str  # The query input for product querying

# Define the Response Model for product query
class ProductQueryResponse(BaseModel):
    input_text: str
    response_text: str
    model_role: str
    model_type: str
    sources: List[Dict]  # List of sources from which the response was generated
# Define the API endpoint to query product information
@app.post("/query_product/", response_model=ProductQueryResponse)
async def query_product_api(data: ProductQueryRequest):
    # Call the external function to query the product information
    result = query_with_agent(data.query)
    
    # If the result is not in the expected format, raise an HTTP exception
    if not isinstance(result, dict):
        raise HTTPException(status_code=500, detail="Error querying product information")
    
    # Ensure the necessary keys are in the result before returning
    expected_keys = ['input_text', 'response_text', 'model_role', 'model_type', 'sources']
    for key in expected_keys:
        if key not in result:
            raise HTTPException(status_code=500, detail=f"Missing key in result: {key}")
    
    return result
# Define the Request Model for code validation
class CodeValidationRequest(BaseModel):
    input_text: str  # The code to validate
    coding_standards_pdf: str = Body(..., embed=True)

# Define the Response Model for validation result
class CodeValidationResponse(BaseModel):
    text: str  # The validation feedback

# Define the API endpoint to validate code
@app.post("/validate_code/", response_model=CodeValidationResponse)
async def validate_code_api(data: CodeValidationRequest):
    print(data.coding_standards_pdf)
    try:
        # Step 1: Decode the base64 PDF into binary data
        pdf_binary = base64.b64decode(data.coding_standards_pdf)

        # Step 2: Extract text from the binary PDF using PyMuPDF
        coding_standards_text = extract_text_from_pdf(pdf_binary)

        # Call the validate_code function to validate the code against the extracted coding standards from the PDF
        validation_result = validate_code(
            input_text=data.input_text, 
            coding_standards_pdf=coding_standards_text  # Pass the binary data of the PDF
        )
        
        # If the result is not in the expected format, raise an HTTP exception
        if not isinstance(validation_result, dict):
            raise HTTPException(status_code=500, detail="Error validating code")

        # Return the validation response
        return validation_result

    except Exception as e:
        # Handle unexpected errors
        raise HTTPException(status_code=500, detail=str(e))


# Utility function to extract text from PDF binary data (PyMuPDF)
import fitz  # PyMuPDF to handle PDF files

def extract_text_from_pdf(pdf_binary: bytes):
    """Extract text from a PDF binary."""
    text = ""
    doc = fitz.open(stream=pdf_binary, filetype="pdf")  # Use stream to read binary content
    for page in doc:
        text += page.get_text()  # Extract text from each page
    return text




# Define the Request Model for code documentation query
class CodeDocRequest(BaseModel):
    input_code: str  # The code input for documentation generation

# Define the Response Model for the generated code documentation
class CodeDocResponse(BaseModel):
    docx_base64: str  # The base64-encoded .docx file content
    pdf_base64: str   # The base64-encoded .pdf file content

# Define the API endpoint to generate code documentation and return base64 .docx
@app.post("/generate_code_doc/", response_model=CodeDocResponse)
async def generate_code_documentation_api(data: CodeDocRequest):
    try:
        # Call the function to generate the documentation and return base64-encoded .docx file
        result= generate_and_return_base64_doc(data.input_code)
        docx_base64 = result["docx_base64"]
        pdf_base64 = result["pdf_base64"]

        return CodeDocResponse(docx_base64=docx_base64, pdf_base64=pdf_base64)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating documentation: {str(e)}")

# # Request model
# class VideoDocRequest(BaseModel):
#     data: Dict  # The JSON data containing the transcript

# # Response model
# class VideoDocResponse(BaseModel):
#     docx_base64: str  # The base64-encoded .docx file content

# @app.post("/generate_video_doc/", response_model=VideoDocResponse)
# async def generate_video_documentation_api(request: VideoDocRequest):
#     try:
#         # Call the function to generate video documentation and return base64-encoded .docx
#         docx_base64 = generate_video_documentation(request.data)
#         return VideoDocResponse(docx_base64=docx_base64)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error generating video documentation: {str(e)}")
    

import base64
import imghdr
import magic

def get_file_type(base64_string):
    # Decode the base64 string
    file_data = base64.b64decode(base64_string)
    
    # Use the magic library to identify the file type
    mime = magic.Magic(mime=True)
    file_type = mime.from_buffer(file_data)
    
    return file_type
# # Request model
# class VideoDocRequest(BaseModel):
#     data: str  # The JSON data containing the transcript

# # Response model
# class VideoDocResponse(BaseModel):
#     docx_base64: str  # The base64-encoded .docx file content

# @app.post("/generate_video_doc/", response_model=VideoDocResponse)
# async def generate_video_documentation_api(request: VideoDocRequest):
#     try:
#         # Call the function to generate video documentation and return base64-encoded .docx
#         filetype=get_file_type(request.data)
#         docx_base64=""
#         if filetype == "text/plain":
#             json_string = base64.b64decode(request.data).decode('utf-8')
#             # Load the JSON string into a dictionary
#             json_dict = json.loads(json_string)
#             docx_base64 = generate_video_documentation(json_dict)
#         else:
#             docx_base64= generate_documentation_from_base64_video(request.data)
#         return VideoDocResponse(docx_base64=docx_base64)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error generating video documentation: {str(e)}")
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import base64
import json

# Request model
class VideoDocRequest(BaseModel):
    data: str  # The JSON data containing the transcript

# Response model
class VideoDocResponse(BaseModel):
    docx_base64: str  # The base64-encoded .docx file content
    pdf_base64: str   # The base64-encoded .pdf file content

@app.post("/generate_video_doc/", response_model=VideoDocResponse)
async def generate_video_documentation_api(request: VideoDocRequest):
    try:
        # Call the function to generate video documentation and return base64-encoded .docx and .pdf
        filetype = get_file_type(request.data)
        docx_base64 = ""
        pdf_base64 = ""
        
        if filetype == "text/plain":
            json_string = base64.b64decode(request.data).decode('utf-8')
            # Load the JSON string into a dictionary
            json_dict = json.loads(json_string)
            # Generate both .docx and .pdf files
            result = generate_video_documentation(json_dict)
            docx_base64 = result["docx_base64"]
            pdf_base64 = result["pdf_base64"]
        else:
            # Assuming the video data is in base64 and can be processed
            result = generate_documentation_from_base64_video(request.data)
            docx_base64 = result["docx_base64"]
            pdf_base64 = result["pdf_base64"]
        
        # Return the response with both .docx and .pdf base64
        return VideoDocResponse(docx_base64=docx_base64, pdf_base64=pdf_base64)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating video documentation: {str(e)}")





# Request model
class BacklogAnalyzerRequest(BaseModel):
    data: str  # Input backlog data

# Response model
class BacklogAnalyzerResponse(BaseModel):
    product_roadmap: str
    talent_planning: str
    talent_reskilling: str

@app.post("/analyze_backlog/", response_model=BacklogAnalyzerResponse)
async def analyze_backlog_api(request: BacklogAnalyzerRequest):
    """
    API endpoint to analyze backlogs and generate:
    1. Product Roadmap
    2. Talent Planning/Sourcing
    3. Talent Reskilling Plan
    """
    try:
        # Call the function to process the backlog
        result = Backlog_analyzer_generate_outputs(request.data)
        
        # Ensure the result contains all expected keys
        if not all(key in result for key in ["Product Roadmap", "Talent Planning/ Sourcing", "Talent Reskilling"]):
            raise ValueError("Missing keys in the output of Backlog_analyzer_generate_outputs")

        # Return the structured response
        return BacklogAnalyzerResponse(
            product_roadmap=result["Product Roadmap"],
            talent_planning=result["Talent Planning/ Sourcing"],
            talent_reskilling=result["Talent Reskilling"]
        )
    except Exception as e:
        # Raise HTTP 500 error for any exceptions
        raise HTTPException(status_code=500, detail=f"Error analyzing backlog: {str(e)}")





# Request model
class TicketAnalyzerRequest(BaseModel):
    binary_content: str  # Input binary string

# Response model
class TicketAnalyzerResponse(BaseModel):
    AUS: Dict[str, Any]
    EU: Dict[str, Any]
    USA: Dict[str, Any]

@app.post("/analyze_tickets/", response_model=TicketAnalyzerResponse)
async def analyze_tickets_api(request: TicketAnalyzerRequest):
    """
    API endpoint to analyze tickets for AUS, EU, and USA.
    """
    try:
        aus_result = ticket_analyzer_AUS(request.binary_content)
        eu_result = ticket_analyzer_EU(request.binary_content)
        usa_result = ticket_analyzer_USA(request.binary_content)

        return TicketAnalyzerResponse(
            AUS=aus_result,
            EU=eu_result,
            USA=usa_result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing tickets: {str(e)}")





# Request model
class ManageApplicationRequest(BaseModel):
    binary_content: str  # Input binary string

# Response model
class ManageApplicationResponse(BaseModel):
    Master: Dict[str, Any]
    

@app.post("/manage_application/", response_model=ManageApplicationResponse)
async def manage_appliaction_api(request: ManageApplicationRequest):
    """
    API endpoint to analyze tickets for AUS, EU, and USA.
    """
    try:
        master_result = ticket_analyzer_master(request.binary_content)
        

        return ManageApplicationResponse(
            
            Master=master_result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing tickets: {str(e)}")



# Request model
class TicketDistributionRequest(BaseModel):
    binary_content: str  # Input binary string

# Response model
class TicketDistributionResponse(BaseModel):
    Master: Dict[str, Any]
    

@app.post("/ticket_distribution/", response_model=TicketDistributionResponse)
async def ticket_distribution_api(request: TicketDistributionRequest):
    """
    API endpoint to analyze tickets for AUS, EU, and USA.
    """
    try:
        master_result = process_file_and_generate_base64_dis(request.binary_content)

        return TicketDistributionResponse(
            Master=master_result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing tickets: {str(e)}")



# Request model
class SLAReportRequest(BaseModel):
    binary_content: str  # Input binary string

# Response model
class SLAReportResponse(BaseModel):
    Master: Dict[str, Any]
    

@app.post("/sla_report/", response_model=SLAReportResponse)
async def sla_report_api(request: SLAReportRequest):
    """
    API endpoint to analyze SLA reports for AUS, EU, and USA.
    """
    try:
        master_result = process_file_and_generate_base64_sla(request.binary_content)

        return SLAReportResponse(
            Master=master_result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing SLA reports: {str(e)}")
