# Import your validate_code function (assuming it's in `code_validation.py` file)
from external.azure.code_validation import validate_code

# Define your input code and the path to the PDF with coding standards
input_code = """
def example_function(a, b):
    # This function adds two numbers
    return a + b
"""

coding_standards_pdf = "python_coding_standards.pdf"  # Update with the actual path

# Call the function to validate the code
validation_result = validate_code(input_text=input_code, coding_standards_pdf=coding_standards_pdf)

# Print or process the result
print("Validation Result:")
print(validation_result['text'])

# If you want to access the validation feedback:
print("\nFeedback:")
print(validation_result.get("response_text"))
