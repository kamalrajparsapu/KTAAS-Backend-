import os
import subprocess
import base64
from genaicore import azure_gpt4_openai_text_chat_llm
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate

# Template for generating code documentation
code_doc_template = """
You are a technical writer tasked with creating code documentation for the following code. Write a high-level overview of the codebase that provides a brief description of the project's purpose, main components, variables, and how they interact with each other. Include any relevant information about the technologies and programming languages used.

Below is the code for which documentation is required:
{input_code}
You should organize the documentation with relevant headings based on the code you have received. The headings provided below are examples, and you should select and adapt them as appropriate for the given code. The response should be written in **Markdown** format.
Project Overview (1.1 Purpose, 1.2 Scope, 1.3 Technologies and Tools Used), 2. Code Structure (2.1 Main Modules/Files, 2.2 File Organization, 2.3 Key Variables and Data Structures), 3. Core Logic (3.1 Key Functions/Methods, 3.2 Flow and Interactions), 4. How to Run the Code. ..etc
"""

# Function to generate code documentation using LLMChain
def generate_code_documentation(input_code: str) -> str:
    inputs = {
        "input_code": input_code
    }
    prompt_template = PromptTemplate(template=code_doc_template, input_variables=["input_code"])
    # Initialize LLMChain with the GPT-4 model and prompt template
    llm_chain = LLMChain(
        llm=azure_gpt4_openai_text_chat_llm, 
        prompt=prompt_template
    )
    
    # Generate the documentation using the chain
    llm_response = llm_chain.invoke({"input_code": input_code})
    
    return llm_response['text']

# Save markdown content to file
def save_markdown_to_file(documentation: str, file_path: str):
    with open(file_path, 'w') as file:
        file.write(documentation)

    print(f"Markdown content has been saved to {file_path}")

# Convert Markdown file to .docx using pandoc
def convert_md_to_docx(md_file: str, docx_file: str, template_file: str = None):
    try:
        command = ["pandoc", md_file, "-o", docx_file]
        if template_file:
            command.extend(["--reference-doc", template_file])
        
        subprocess.run(command, check=True)
        print(f"Successfully converted {md_file} to {docx_file}")
    except subprocess.CalledProcessError as e:
        print(f"Error during conversion: {e}")

# Convert .docx to Base64
def convert_docx_to_base64(docx_file_path: str) -> str:
    with open(docx_file_path, "rb") as docx_file:
        docx_binary = docx_file.read()
    return base64.b64encode(docx_binary).decode('utf-8')

# Main function to generate, save, and convert documentation
def generate_and_return_base64_doc(input_code: str, output_dir: str = './'):
    # Step 1: Generate markdown documentation
    documentation = generate_code_documentation(input_code)
    
    # Step 2: Save the markdown to a .md file
    markdown_file_path = os.path.join(output_dir, 'code_documentation.md')
    save_markdown_to_file(documentation, markdown_file_path)
    docx_file_path = "video_documentation.docx"
    pdf_file_path = "video_documentation.pdf"

    # Convert .md to .docx
    convert_md_to_docx(markdown_file_path, docx_file_path)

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
    
    # # Step 3: Convert the markdown file to .docx
    # docx_file_path = os.path.join(output_dir, 'code_documentation.docx')
    # convert_md_to_docx(markdown_file_path, docx_file_path)
    
    # # Step 4: Convert the .docx file to a base64 string
    # base64_docx = convert_docx_to_base64(docx_file_path)
    
    # # Clean up: Remove the temporary files
    # os.remove(markdown_file_path)
    # os.remove(docx_file_path)
    
    # # Return the base64-encoded .docx file
    # return base64_docx

