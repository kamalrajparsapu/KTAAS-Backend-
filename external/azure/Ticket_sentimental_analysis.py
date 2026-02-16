import os
import base64
import shutil
import pandas as pd
import nltk
import json
import matplotlib.pyplot as plt
import seaborn as sns
import re
from nltk.tokenize import word_tokenize
from openpyxl import Workbook
from genaicore import azure_gpt4_openai_text_chat_llm
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from Ticket_Utilities.Privacy import pii_anonymize
import re
import ast
# Ensure NLTK tokenizer is ready
nltk.download('punkt')

# Initialize LLM
llm = azure_gpt4_openai_text_chat_llm

# Sentiment Analysis Prompt
prompt_template = """
For each of the following descriptions, extract the primary sentiment (positive, negative, neutral) and secondary sentiment 
(Informative, Confused, Frustrated, Urgent, Impatient, Concerned, Sympathetic, Defeated, Relieved, Hopeful, Impressed). 
If there is no emotion, instead of the empty just mention the best suitable emotion of your own like in the list.

Also, include the sentence from the description that best corresponds to the secondary sentiment under "cause".

Output the results as a dictionary where the key is the description's index in the list, and the value is another dictionary 
containing "primary", "secondary", and "cause". The cause should only be the sentence that corresponds to the secondary emotion.if there are many just concatenate them with a comma give in the single sentence like string.

Descriptions:
{descriptions}
here i gave like [ list but you do give out put in the dictionary with flower brackets
Output:
[ 
    "0": ["primary": "<primary sentiment>", "secondary": "<secondary sentiment>", "cause": "<sentence>"],
    "1": ["primary": "<primary sentiment>", "secondary": "<secondary sentiment>", "cause": "<sentence>"],
    ...
]
"""
prompt = PromptTemplate(input_variables=["descriptions"], template=prompt_template)
llm_chain = LLMChain(prompt=prompt, llm=llm)


def binary_to_xlsx(base64_string, output_path):
    """Decode Base64 to binary and save as an Excel file."""
    binary_data = base64.b64decode(base64_string)
    with open(output_path, "wb") as file:
        file.write(binary_data)


def extract_dictionary_from_string(input_string):
    # Regular expression to match key-value pairs inside the brackets
    # pattern = r'"(\d+)": \[("primary": ".*?", "secondary": ".*?", "cause": ".*?")\]'

    # # Find all matches
    # matches = re.findall(pattern, input_string)

    # # Convert matches into a dictionary
    # result = {key: dict(ast.literal_eval("{" + values + "}")) for key, values in matches}
    # return result
    match = re.search(r'\{.*\}', input_string.strip(), re.DOTALL)
    # print(input_string)
    if match:
        dict_str = match.group(0)  # Extract the matched dictionary string
        try:
            # Convert the string into a dictionary using json.loads
            return json.loads(dict_str)
        except json.JSONDecodeError:
            print("Failed to decode the string into a dictionary.")
            return None
    else:
        print("No dictionary found in the string.")
        return None


def get_sentiment_from_langchain(formatted_descriptions):
    # Prepare the input dictionary with descriptions
    inputs = {"descriptions": formatted_descriptions}

    # Call the LLM with the batch
    response = llm_chain.run(inputs)

    sentiments=extract_dictionary_from_string(response)

    return sentiments


def process_excel_file(excel_file):
    """Process the 'EU Incidents' sheet for sentiment analysis."""
    df = pd.read_excel(excel_file, sheet_name="EU Incidents")

        # Clean the Description column by removing extra spaces and newline characters
    df['Description'] = df['Description'].str.replace(r'\s+', ' ', regex=True).str.strip().replace('\n', ' ', regex=True)

    # Create a new column with the number of tokens (words) using NLTK word_tokenize
    # df['token_count'] = df['Description'].apply(lambda x: len(word_tokenize(x)))
    df['token_count'] = df['Description'].apply(lambda x: len(x.split()))

    # Filter rows where token_count is between 100 and 200
    df_filtered = df[(df['token_count'] >= 100) & (df['token_count'] <= 150)]

    # Sort the filtered DataFrame by token count in descending order (more words first)
    df_sorted = df_filtered.sort_values(by='token_count', ascending=False)

    # Select the first 100 rows
    df_top_100 = df_sorted.head(50)

    # Drop the token_count column if not needed
    df_top_100 = df_top_100.drop(columns=['token_count'])

    # Reset the index and set the new index starting from 1
    df_top_100 = df_top_100.reset_index(drop=True)
    df=df_top_100.copy()
    df['New_Description'] = df['Description'].apply(pii_anonymize)
    df = df.reset_index(drop=True)
    # Assuming you have the full DataFrame `df`
    chunk_size = 50
    num_chunks = (len(df) // chunk_size) + (1 if len(df) % chunk_size != 0 else 0)  # Calculate the number of chunks

    # Iterate over the DataFrame in chunks of 50
    for chunk_idx in range(num_chunks):
        # Get the current chunk of rows
        start_idx = chunk_idx * chunk_size
        end_idx = min((chunk_idx + 1) * chunk_size, len(df))
        
        # Slice the DataFrame for the current chunk
        chunk = df.iloc[start_idx:end_idx]
        
        # Format the descriptions into a single string for sentiment analysis
        formatted_descriptions = "\n".join([f"{i}: {desc}" for i, desc in enumerate(chunk['New_Description'])])

        # Process the formatted descriptions directly to get sentiments
        sentiments = get_sentiment_from_langchain(formatted_descriptions)

        # Assuming 'sentiments' is a dictionary or list of dictionaries containing primary and secondary sentiment values
        # Check if sentiments is empty before proceeding
        if not sentiments:
            print(sentiments)
        else:
            # Iterate over the sentiments dictionary
            for key, sentiment in sentiments.items():
                try:
                    # Convert string key to integer index and adjust to global index
                    i = int(key) + start_idx
                    
                    # Ensure the index is within the valid range
                    if i < len(df):  
                        # Update the DataFrame with the sentiment values and the original index
                        df.loc[i, 'primary'] = sentiment['primary']
                        df.loc[i, 'secondary'] = sentiment['secondary']
                        df.loc[i, 'cause'] = sentiment['cause']
                    else:
                        raise IndexError(f"Index {i} is out of bounds for the DataFrame.")
                
                except Exception as e:
                    # Handle any exception (e.g., index errors, missing keys, etc.)
                    print(f"Error processing sentiment for key {key}: {e}")
    # print(df[['New_Description', 'primary', 'secondary', 'cause']])
    # df_filtered=df.copy()
    # Save results
    output_folder = "Sentiment_Analysis"
    os.makedirs(output_folder, exist_ok=True)
    # Save DataFrame to Excel
    output_file = os.path.join(output_folder, "sentiment_analysis.xlsx")
    df.to_excel(output_file, index=False)

    # Generate plots
    generate_plots(df, output_folder)

    return output_folder


def generate_plots(df, folder):
    """Generate and save sentiment distribution pie charts."""
    plt.figure(figsize=(8, 5))
    df["primary"].value_counts().plot.pie(autopct='%1.1f%%', colors=sns.color_palette("viridis", len(df["primary"].unique())))
    plt.title("EU Incidents - Primary Sentiments Distribution")
    plt.ylabel("")
    plt.savefig(os.path.join(folder, "primary_sentiment_pie.png"))
    plt.close()

    plt.figure(figsize=(8, 5))
    sns.countplot(x=df['secondary'], order=df['secondary'].value_counts().index, palette="viridis")
    plt.title("EU Incidents - Secondary Sentiments Distribution")
    plt.xlabel("Secondary Sentiment")
    plt.ylabel("Count")
    plt.xticks(rotation=45)
    plt.savefig(os.path.join(folder, "secondary_sentiment_pie.png"), bbox_inches='tight')
    plt.close()


def folder_to_base64(folder_path):
    """Convert all files in a folder to a Base64 dictionary."""
    base64_dict = {}
    for root, _, files in os.walk(folder_path):
        for filename in files:
            file_path = os.path.join(root, filename)
            with open(file_path, "rb") as file:
                base64_dict[filename] = base64.b64encode(file.read()).decode("utf-8")
    return base64_dict


def process_file_and_generate_base64_sentiment(binary_string):
    """Main function to process binary Excel file and return Base64 dictionary."""
    output_path = "output.xlsx"
    binary_to_xlsx(binary_string, output_path)

    main_folder = process_excel_file(output_path)

    return folder_to_base64(main_folder)
