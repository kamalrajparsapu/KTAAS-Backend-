from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
    MessagesPlaceholder
)


chat_code_generation_prompt_template = ChatPromptTemplate(
    messages=[
        SystemMessagePromptTemplate.from_template(
            "Generate code as per the following query: "
        ),
        # The `variable_name` here is what must align with memory
        MessagesPlaceholder(variable_name="chat_history"),
        #MessagesPlaceholder.from_template("{chat_history}"),
        HumanMessagePromptTemplate.from_template("{input}")
    ]
)

code_documentation_prompt_template = ChatPromptTemplate(
    messages=[
        SystemMessagePromptTemplate.from_template(
            "You are a technical writer tasked with creating code documentation for a following code. Write a high-level overview of the codebase that provides a brief description of the project's purpose, main components, variables and how they interact with each other. Include any relevant information about the technologies and programming languages used."
        ),
        # The `variable_name` here is what must align with memory
        MessagesPlaceholder(variable_name="chat_history"),
        #MessagesPlaceholder.from_template("{chat_history}"),
        HumanMessagePromptTemplate.from_template("{input}")
    ]
)
# Define the error category prompt template
error_category_prompt_template = ChatPromptTemplate(
    messages=[
        SystemMessagePromptTemplate.from_template(
            "You are a system that classifies given api and error messages into predefined categories. Based on the following API name and error message, provide the appropriate error category. If unsure, return 'Unknown'."
        ),
        MessagesPlaceholder(variable_name="chat_history"),
        HumanMessagePromptTemplate.from_template("{input}")
    ]
)

ai_assistant_chat_prompt_template = ChatPromptTemplate(
    messages=[
        SystemMessagePromptTemplate.from_template(
            "You are an AI assistant that helps people find information."
        ),
        # The `variable_name` here is what must align with memory
        MessagesPlaceholder(variable_name="chat_history"),
        #MessagesPlaceholder.from_template("{chat_history}"),
        HumanMessagePromptTemplate.from_template("{input}")
    ]
)
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder, SystemMessagePromptTemplate, HumanMessagePromptTemplate

chat_code_quality_prompt_template = ChatPromptTemplate(
    messages=[
        SystemMessagePromptTemplate.from_template(
            "You are developing an automated code review tool for the Engineering department of a technology/software company. Given a code snippet or file, analyze the code's quality and provide suggestions for improvement. Identify issues such as code smells, anti-patterns, potential bugs, performance bottlenecks, security vulnerabilities, error handling, exception management, and hard-coded values. Offer actionable recommendations to address these issues and improve the overall quality of the code. and response be under 2000 tokens"
        ),
        MessagesPlaceholder(variable_name="chat_history"),
        HumanMessagePromptTemplate.from_template("{input}")
    ]
)


from langchain.prompts import PromptTemplate

# Define a custom prompt template for validating code against coding standards
code_validation_prompt_template =  ChatPromptTemplate(
    messages=[
        # System-level message to explain the task
        SystemMessagePromptTemplate.from_template(
            "You are a code validation assistant. Your task is to validate whether the provided code follows the given coding standards. "
            "For each standard, if the code violates it, you should return the exact parts of the code (line by line) that do not follow the standard, along with a brief explanation of the violation."
        ),
        
        # The code input message
        HumanMessagePromptTemplate.from_template(
            "The code to validate is as follows:\n\n{input}\n\nPlease validate the code against the following coding standards."
        ),
        
        # The coding standards to validate against
        HumanMessagePromptTemplate.from_template(
            "The coding standards to validate the code against are as follows:\n\n{coding_standards}"
        ),
        
        # Request for validation feedback focused on showing only the violated code parts, dynamic to any standard
        HumanMessagePromptTemplate.from_template(
            "Now, please validate the code according to the provided coding standards. "
            "If any part of the code violates a standard, extract and provide the exact part of the code that is problematic, along with a brief explanation of why it violates the standard. "
            "Only include lines of code that violate the standards and be specific about the violations. The explanation should focus only on the violation in that particular line."
        )
    ]
)







# PromptTemplate(
#     input_variables=["input", "coding_standards"],
#     template="""
# You are a code validation assistant. Your task is to validate whether the provided code follows the given coding standards. For each standard, check if the code follows the rules and provide detailed feedback for each one.

# Here is the code that needs to be validated:
# {input}

# Here are the coding standards:
# {coding_standards}

# Now, please validate the code against each of the following standards and provide feedback on whether the code adheres to each standard or not:

# Provide your validation for each standard and feedback accordingly.
# """
# )
