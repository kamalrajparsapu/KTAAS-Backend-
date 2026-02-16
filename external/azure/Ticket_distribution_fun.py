import os
import base64
import shutil
import pandas as pd
# from Sla_report_generation import process_and_save_df
from Ticket_Utilities.Ticket_Distributions import save_distribution_plots

def binary_to_xlsx(base64_string, output_path):
    binary_data = base64.b64decode(base64_string)  # Decode Base64 to binary
    with open(output_path, "wb") as file:
        file.write(binary_data)

def process_excel_file(excel_file):
    """
    Process the Excel file, generate reports, and move processed folders.
    """
    file_name = os.path.splitext(os.path.basename(excel_file))[0] + "_Ticket_distributions"
    
    # Read the Excel file
    xls = pd.ExcelFile(excel_file)

    # Create a dictionary of dataframes
    dfs = {sheet_name: xls.parse(sheet_name) for sheet_name in xls.sheet_names}

    folder_list = []
    
    # Iterate over the dictionary and process each sheet
    for sheet_name, df in dfs.items():
        k = save_distribution_plots(df, sheet_name)
        if k != "0":
            folder_list.append(k)

    # Path to the main folder
    main_folder = file_name

    # Create the main folder if it doesn't exist
    if not os.path.exists(main_folder):
        os.makedirs(main_folder)

    # Move each folder into the main folder
    for folder in folder_list:
        if os.path.exists(folder):
            shutil.move(folder, os.path.join(main_folder, folder))
            print(f'Moved {folder} to {main_folder}')
        else:
            print(f'{folder} does not exist')
    
    return main_folder

def folder_to_base64(folder_path):
    """
    Convert all files in a folder to a base64 dictionary.
    """
    base64_dict = {}
    for root, _, files in os.walk(folder_path):
        for filename in files:
            file_path = os.path.join(root, filename)
            with open(file_path, 'rb') as file:
                file_content = file.read()
                base64_content = base64.b64encode(file_content).decode('utf-8')
                relative_path = os.path.relpath(file_path, folder_path)
                base64_dict[relative_path] = base64_content
    return base64_dict

def process_file_and_generate_base64_dis(binary_string):
    """
    Process the binary file, generate reports, and return the base64 dictionary of the output folder.
    """
    # Step 1: Convert the binary string to an Excel file
    output_path = 'output.xlsx'
    binary_to_xlsx(binary_string, output_path)
    
    # Step 2: Process the Excel file
    main_folder = process_excel_file(output_path)
    
    # Step 3: Convert the processed folder to base64
    base64_files = folder_to_base64(main_folder)
    
    return base64_files