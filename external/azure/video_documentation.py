import base64
import subprocess
from langchain import LLMChain, OpenAI
from langchain.prompts import PromptTemplate
from genaicore import azure_gpt4_openai_text_chat_llm
import uuid

# Function to extract transcripts from nested JSON
def extract_transcripts(data):
    transcripts = []

    def recursive_extract(d):
        if isinstance(d, dict):
            for key, value in d.items():
                if key == 'transcript':
                    transcripts.append(value)
                else:
                    recursive_extract(value)
        elif isinstance(d, list):
            for item in d:
                recursive_extract(item)

    recursive_extract(data)
    return transcripts

# Define the prompt template for generating documentation from meeting transcripts
prompt_template = """
You are an expert in generating in-depth detailed documentation in markdown format from meeting transcripts and other details.
Given the following information, generate a comprehensive documentation. Ensure that the documentation is detailed and does not miss anything related to the topic. Do not mention the details of the meeting like date, time, attendees. Focus only on the information regarding the meeting and the main theme of the meeting. Also, include all the information in a detailed manner related to it, making it look like a KT document and not the meeting document like conversations those things:

{data}

Documentation:
"""

# Create the prompt
prompt = PromptTemplate(template=prompt_template, input_variables=["data"])

# Function to generate documentation
def generate_video_documentation(data):
    # Extract transcripts from JSON data
    transcripts = extract_transcripts(data)

    # Concatenate the list of strings into a single string
    concatenated_string = ' '.join(transcripts)

    # Initialize the LLMChain with OpenAI model
    llm = azure_gpt4_openai_text_chat_llm
    llm_chain = LLMChain(prompt=prompt, llm=llm)

    # Generate the documentation from concatenated transcript
    documentation = llm_chain.run(data=concatenated_string)

    # Convert documentation to markdown
    markdown_content = f"# Video Documentation\n\n{documentation}"

    # Save markdown content to a file
    output_file = "video_documentation.md"
    with open(output_file, 'w') as file:
        file.write(markdown_content)
    docx_file_path = "video_documentation.docx"
    pdf_file_path = "video_documentation.pdf"

    # Convert .md to .docx
    convert_md_to_docx(output_file, docx_file_path)

    # Convert .docx to .pdf
    convert_md_to_docx(docx_file_path, pdf_file_path)

    # Encode both .docx and .pdf files to base64
    with open(docx_file_path, "rb") as docx_file:
        docx_base64 = base64.b64encode(docx_file.read()).decode('utf-8')

    with open(pdf_file_path, "rb") as pdf_file:
        pdf_base64 = base64.b64encode(pdf_file.read()).decode('utf-8')

    # Return both base64 files in the response dictionary
    response = {
        "docx_base64": docx_base64,
        "pdf_base64": pdf_base64
    }

    return response
    
    # # Convert markdown to .docx using Pandoc
    # docx_file_path = "video_documentation.docx"
    # convert_md_to_docx(output_file, docx_file_path)

    # # Return the base64-encoded docx file
    # with open(docx_file_path, "rb") as docx_file:
    #     docx_base64 = base64.b64encode(docx_file.read()).decode('utf-8')

    # return docx_base64

# Utility function to convert markdown to docx
def convert_md_to_docx(md_file, docx_file):
    try:
        # Build the pandoc command
        command = ["pandoc", md_file, "-o", docx_file]
        subprocess.run(command, check=True)
        print(f"Successfully converted {md_file} to {docx_file}")
    except subprocess.CalledProcessError as e:
        print(f"Error during conversion: {e}")


