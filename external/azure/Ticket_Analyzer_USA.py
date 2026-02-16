import os
import base64
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def binary_to_xlsx(base64_string, output_path):
    binary_data = base64.b64decode(base64_string)  # Decode Base64 to binary
    with open(output_path, "wb") as file:
        file.write(binary_data)

def process_excel_file(excel_file):
    """
    Process the Excel file and return a dictionary of dataframes.
    """
    xls = pd.ExcelFile(excel_file)
    dfs = {sheet_name: xls.parse(sheet_name) for sheet_name in xls.sheet_names}
    return dfs

def analyze_eu_incidents(dfs):
    """
    Analyze EU Incidents data and generate visualizations.
    """
    usa_incidents_df = dfs['USA Incidents'].copy()
    
# Ensure the 'Created' column is in datetime format
    usa_incidents_df['Created'] = pd.to_datetime(usa_incidents_df['Created'])

    # Extract the month and year from the 'Created' column
    usa_incidents_df['Month'] = usa_incidents_df['Created'].dt.to_period('M')

    # Group by month and count the number of incidents
    monthly_incidents = usa_incidents_df.groupby('Month').size()

    # Plot the bar graph
    plt.figure(figsize=(12, 6))
    ax = monthly_incidents.plot(kind='bar', color='coral')
    plt.title('Monthly Number of Incidents Created In USA')
    plt.xlabel('Month')
    plt.ylabel('Number of Incidents')
    plt.xticks(rotation=45)

    # Add the value on top of each bar
    for p in ax.patches:
        # Get the height of each bar (incident count)
        height = p.get_height()
        # Add the value on top of the bar
        ax.annotate(str(height), 
                    (p.get_x() + p.get_width() / 2., height), 
                    ha='center', va='center', 
                    fontsize=10, color='black', 
                    xytext=(0, 5), textcoords='offset points')

    # Ensure the directory exists
    output_dir = 'USA/USA_incident'
    os.makedirs(output_dir, exist_ok=True)

    # Save the figure
    plt.savefig(os.path.join(output_dir, 'Monthly_incident_created.png'))
    plt.tight_layout()
    # plt.show()
    
# Ensure 'Month' column is in datetime format, converting it if it's in PeriodDtype
    if pd.api.types.is_period_dtype(usa_incidents_df['Month']):
        usa_incidents_df['Month'] = usa_incidents_df['Month'].dt.to_timestamp()

    # Calculate the total count for each month
    monthly_total_count = usa_incidents_df.groupby(usa_incidents_df['Month'].dt.strftime('%B %Y')).size().reset_index(name='Total Count')
    monthly_total_count.sort_values(by='Month', inplace=True)

    # Calculate the overall total count
    overall_total_count = monthly_total_count['Total Count'].sum()

    # Add the overall total count as a new row
    total_row = pd.DataFrame({'Month': ['Overall Total'], 'Total Count': [overall_total_count]})
    monthly_total_count = pd.concat([monthly_total_count, total_row], ignore_index=True)

    # Create the directory if it doesn't exist
    output_dir = 'USA/USA_incident'
    os.makedirs(output_dir, exist_ok=True)

    # Save the monthly and total count to a new sheet in the same Excel file
    with pd.ExcelWriter(os.path.join(output_dir, 'monthly_summary.xlsx'), mode='w', engine='openpyxl') as writer:
        monthly_total_count.to_excel(writer, sheet_name='Monthly and Total Count', index=False)

    print("Monthly and total counts saved to 'Monthly and Total Count' sheet in 'monthly_summary.xlsx'.")
    # Read the Excel file
    file_path = r"USA\USA_incident\monthly_summary.xlsx"

    # Use openpyxl engine for updating existing sheets
    with pd.ExcelWriter(file_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
        df = pd.read_excel(file_path, sheet_name='Monthly and Total Count')

        # Filter out the row with 'Overall Total'
        df_filtered = df[df['Month'] != 'Overall Total']

        # Convert the 'Month' column to datetime
        df_filtered['Month-1'] = pd.to_datetime(df_filtered['Month'], format='%B %Y')

        # Sort the DataFrame by the 'Month' column
        df_sorted = df_filtered.sort_values(by='Month-1')
        df_sorted.drop(columns='Month-1', inplace=True)

        # Append the 'Overall Total' row back
        overall_total = df[df['Month'] == 'Overall Total']
        df_sorted = pd.concat([df_sorted, overall_total], ignore_index=True)

        # Save the sorted DataFrame back to the same sheet without affecting other sheets
        df_sorted.to_excel(writer, sheet_name='Monthly and Total Count', index=False)

    print("Data updated successfully.")

def analyze_eu_requests(dfs):
    """
    Analyze EU Requests data and generate visualizations.
    """
    usa_requests_df = dfs['USA Requests'].copy()
    usa_requests_df['Item'] = usa_requests_df['Item'].fillna('Unknown')
    # Get the top 15 items
    # Get the top 15 items
    top_15_items_usa = usa_requests_df['Item'].value_counts().nlargest(15).index

    # Replace items not in the top 15 with 'Others'
    usa_requests_df['Item'] = usa_requests_df['Item'].apply(lambda x: x if x in top_15_items_usa else 'Others')

    # Display the updated dataframe to verify
    print(usa_requests_df['Item'].value_counts())

    # Plot monthly requests
    # Ensure the 'Created' column is in datetime format
    usa_requests_df['Created'] = pd.to_datetime(usa_requests_df['Created'])

    # Extract the month and year from the 'Created' column
    usa_requests_df['Month'] = usa_requests_df['Created'].dt.to_period('M')

    # Group by month and count the number of requests
    monthly_requests_usa = usa_requests_df.groupby('Month').size()

    # Plot the histogram
    plt.figure(figsize=(12, 6))
    ax = monthly_requests_usa.plot(kind='bar', color='navy')
    plt.title('Monthly Number of Requests Created In the USA')
    plt.xlabel('Month')
    plt.ylabel('Number of Requests')
    plt.xticks(rotation=45)

    # Add the value on top of each bar
    for p in ax.patches:
        # Get the height of each bar (request count)
        height = p.get_height()
        # Add the value on top of the bar
        ax.annotate(str(height), 
                    (p.get_x() + p.get_width() / 2., height), 
                    ha='center', va='center', 
                    fontsize=10, color='black', 
                    xytext=(0, 5), textcoords='offset points')

    # Ensure the directory exists
    output_dir = 'USA/USA_requests'
    os.makedirs(output_dir, exist_ok=True)

    # Save the figure
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'Monthly_requests_created.png'))
    # plt.show()




    # Plot distribution of business services
    usa_requests_df['Business service'] = usa_requests_df['Business service'].fillna('Unknown')
    business_service_counts_usa = usa_requests_df['Business service'].value_counts()

# Create a gradient color palette from navy blue to coral
    colors_usa = sns.color_palette("blend:coral,navy", n_colors=len(business_service_counts_usa))

    # Plot the pie chart
    plt.figure(figsize=(12, 10))  # Increase figure size
    wedges, texts, autotexts = plt.pie(
        business_service_counts_usa,
        labels=None,  # We'll add custom labels later
        colors=colors_usa,
        startangle=140,
        autopct='',  # We'll add custom percentage and count labels
        pctdistance=0.85,
        textprops={'color': 'white', 'fontsize': 20}
    )

    # Add a legend with the color palette and labels
    plt.legend(
        wedges,
        [f"{label} {100 * count / business_service_counts_usa.sum():.1f}% ({count})" for label, count in business_service_counts_usa.items()],
        title="Business Services",
        loc="center left",
        bbox_to_anchor=(1.1, 0.5)  # Adjusted the position of the legend to add padding to the right
    )

    # Set title
    plt.title("Distribution of Business Services in USA Requests", fontsize=16, pad=20)

    # Ensure the directory exists
    output_dir = 'USA/USA_requests'
    os.makedirs(output_dir, exist_ok=True)

    # Save the figure with a tight layout and extra padding for the legend
    plt.tight_layout(pad=9.0)

    # Save the figure
    plt.savefig(os.path.join(output_dir, 'business_service_distribution.png'))

    # Show the plot
    # plt.show()
    # Plot item counts
    # Get the value counts for 'Item'
    # Get the value counts for 'Item'
    item_counts_usa = usa_requests_df['Item'].value_counts()

    # Plot the bar graph
    plt.figure(figsize=(12, 6))
    ax = item_counts_usa.plot(kind='bar', color='coral')
    plt.title('Number of Items in USA Requests')
    plt.xlabel('Item')
    plt.ylabel('Count')
    plt.xticks(rotation=90)

    # Remove the box (spines)
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Add the value on top of each bar
    for p in ax.patches:
        height = p.get_height()
        ax.annotate(str(height), 
                    (p.get_x() + p.get_width() / 2., height), 
                    ha='center', va='bottom',  
                    fontsize=10, color='black', 
                    xytext=(0, 5), textcoords='offset points')

    # Ensure the directory exists
    output_dir = 'USA/USA_requests'
    os.makedirs(output_dir, exist_ok=True)

    # Save the figure
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'item_counts_usa.png'), dpi=300)
    # plt.show()
    # Save monthly summary to Excel
    # Assuming you have the eu_requests_df DataFrame loaded

# Ensure 'Month' column is in datetime format, converting it if it's in PeriodDtype
    
    # Ensure 'Month' column is in datetime format, converting it if it's in PeriodDtype
    if pd.api.types.is_period_dtype(usa_requests_df['Month']):
        usa_requests_df['Month'] = usa_requests_df['Month'].dt.to_timestamp()

    # Group by 'Month' and 'Item' and get the count of each item for each month
    monthly_summary_requests_usa = usa_requests_df.groupby(['Month', 'Item']).size().reset_index(name='Count')

    # Add a column for percentage
    monthly_summary_requests_usa['Percentage'] = monthly_summary_requests_usa.groupby('Month')['Count'].transform(lambda x: (x / x.sum()) * 100)

    # Sort by 'Month' to ensure chronological order
    monthly_summary_requests_usa = monthly_summary_requests_usa.sort_values(by='Month')

    # Calculate the total for each month
    bottom_total_requests_usa = monthly_summary_requests_usa.groupby('Month')['Count'].sum().reset_index(name='Total')

    # Create the directory if it doesn't exist
    output_dir_requests_usa = 'USA/USA_requests'
    os.makedirs(output_dir_requests_usa, exist_ok=True)

    # Save each month's summary to a separate sheet in an Excel file
    with pd.ExcelWriter(os.path.join(output_dir_requests_usa, 'monthly_summary_requests_usa.xlsx'), mode='w', engine='openpyxl') as writer:
        for month in monthly_summary_requests_usa['Month'].unique():
            month_data_requests_usa = monthly_summary_requests_usa[monthly_summary_requests_usa['Month'] == month]
            month_data_requests_usa = month_data_requests_usa[['Item', 'Count', 'Percentage']]
            
            # Append the sum of 'Count' and 'Percentage' at the bottom of each sheet
            sum_row_requests_usa = pd.DataFrame({
                'Item': ['Total Sum'],
                'Count': [month_data_requests_usa['Count'].sum()],
                'Percentage': [100]  # Percentage is 100 for the total sum
            })
            
            # Append the sum row to the month_data_requests_usa DataFrame
            month_data_requests_usa = pd.concat([month_data_requests_usa, sum_row_requests_usa], ignore_index=True)
            
            # Save the dataframe of each month to a new sheet named by month (month name and year)
            # month_name_requests_usa = month.strftime('%B %Y')  # Month name with year
            month_name_requests_usa = pd.Timestamp(month).strftime('%B %Y')
            month_data_requests_usa.to_excel(writer, sheet_name=month_name_requests_usa, index=False)

    print("Monthly summaries saved to 'monthly_summary_requests_usa.xlsx'.")

    # Calculate the total count for each month
    monthly_total_count_requests_usa = usa_requests_df.groupby(usa_requests_df['Month'].dt.strftime('%B %Y')).size().reset_index(name='Total Count')
    monthly_total_count_requests_usa.sort_values(by='Month', inplace=True)
    # Calculate the overall total count
    overall_total_count_requests_usa = monthly_total_count_requests_usa['Total Count'].sum()

    # Add the overall total count as a new row
    total_row_requests_usa = pd.DataFrame({'Month': ['Overall Total'], 'Total Count': [overall_total_count_requests_usa]})
    monthly_total_count_requests_usa = pd.concat([monthly_total_count_requests_usa, total_row_requests_usa], ignore_index=True)

    # Save the monthly and total count to a new sheet in the same Excel file
    with pd.ExcelWriter(os.path.join(output_dir_requests_usa, 'monthly_summary_requests_usa.xlsx'), mode='a', engine='openpyxl') as writer:
        monthly_total_count_requests_usa.to_excel(writer, sheet_name='Monthly and Total Count', index=False)

    print("Monthly and total counts saved to 'Monthly and Total Count' sheet in 'monthly_summary_requests_usa.xlsx'.")

# Read the Excel file
   # Read the Excel file
    file_path = r"USA\USA_requests\monthly_summary_requests_usa.xlsx"

    # Use openpyxl engine for updating existing sheets
    with pd.ExcelWriter(file_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
        df_requests = pd.read_excel(file_path, sheet_name='Monthly and Total Count')

        # Filter out the row with 'Overall Total'
        df_requests_filtered = df_requests[df_requests['Month'] != 'Overall Total']

        # Convert the 'Month' column to datetime
        df_requests_filtered['Month-1'] = pd.to_datetime(df_requests_filtered['Month'], format='%B %Y')

        # Sort the DataFrame by the 'Month' column
        df_requests_sorted = df_requests_filtered.sort_values(by='Month-1')
        df_requests_sorted.drop(columns='Month-1', inplace=True)

        # Append the 'Overall Total' row back
        overall_total_requests = df_requests[df_requests['Month'] == 'Overall Total']
        df_requests_sorted = pd.concat([df_requests_sorted, overall_total_requests], ignore_index=True)

        # Save the sorted DataFrame back to the same sheet without affecting other sheets
        df_requests_sorted.to_excel(writer, sheet_name='Monthly and Total Count', index=False)


    print("Data updated successfully.")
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

def ticket_analyzer_USA(binary_content):
    """
    Main function to process the binary base64 content and generate outputs.
    """
    # Convert binary content to .xlsx file
    output_xlsx_path = 'output.xlsx'
    binary_to_xlsx(binary_content, output_xlsx_path)

    # Process the Excel file
    dfs = process_excel_file(output_xlsx_path)

    # Analyze EU Incidents and Requests
    analyze_eu_incidents(dfs)
    analyze_eu_requests(dfs)

    # Convert the output folder to base64 dictionary
    base64_files = folder_to_base64('USA')
    return base64_files

# # Example usage
# if __name__ == "__main__":
#     binary_content = b"..."  # Replace with actual binary base64 content
#     result = main(binary_content)
#     print(result)