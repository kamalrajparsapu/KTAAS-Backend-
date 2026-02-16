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
    df_master = dfs['Master'].copy()
    df_master = df_master.loc[:, ~df_master.columns.str.contains('^Unnamed')]
    df_master = df_master[df_master['Functional area name'].notna()]
    # Save the figure
    output_dir = 'Master'
    os.makedirs(output_dir, exist_ok=True)
    # 1)
        
    # Grouping by 'Functional area name' and 'IT App Owner', and counting the applications
    app_counts = df_master.groupby(['Functional area name', 'IT App Owner']).size().reset_index(name='Application Count')

    # Pivoting the table to get a format suitable for a stacked bar chart
    pivot_df = app_counts.pivot(index='Functional area name', columns='IT App Owner', values='Application Count').fillna(0)

    # Plotting
    ax = pivot_df.plot(kind='bar', stacked=False, figsize=(12, 8), colormap='Spectral')

    # Adding labels and title
    plt.title('Number of Applications Managed by IT App Owner within Functional Areas', fontsize=16)
    plt.xlabel('Functional Areas', fontsize=12)
    plt.ylabel('Number of Applications', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.legend(title='IT App Owner', bbox_to_anchor=(1.05, 1), loc='upper left')

    # Add the application counts on top of the bars, excluding zeros
    for p in ax.patches:
        height = p.get_height()
        if height > 0:  # Only add labels for bars with a value greater than 0
            ax.text(p.get_x() + p.get_width() / 2, p.get_height() + 0.05, str(int(height)), 
                    ha='center', va='bottom', fontsize=10)

    # # Save the figure
    # output_dir = 'RFP App List_Analysis by Account Team v01 (1) _ Aflac\\Master'
    # os.makedirs(output_dir, exist_ok=True)
    plt.tight_layout(pad=2.0)

    # Save the figure with a tight layout and extra padding for the legend
    plt.savefig(os.path.join(output_dir, '1)Functional area name vs. IT App Owner.png'))

    # # Display the plot
    # plt.show()

    # 2)
    df_master['IT App Owner'].fillna('Unknown', inplace=True)
    df_master['TCO ($/Year)'] = pd.to_numeric(df_master['TCO ($/Year)'], errors='coerce')
        # Convert 'TCO ($/Year)' to millions
    df_master['TCO ($/Year)'] = df_master['TCO ($/Year)'] / 1_000_000

    # Drop rows with NaN values in 'TCO ($/Year)' and 'Application / system name'
    df_tco = df_master.dropna(subset=['TCO ($/Year)', 'Application / system name'])

    # Create the scatter plot
    plt.figure(figsize=(14, 8))
    plt.scatter(df_tco['Application / system name'], df_tco['TCO ($/Year)'], alpha=0.7)
    plt.title('Total Cost of Ownership for Each Application/System (in Millions)')
    plt.xlabel('Application / System Name')
    plt.ylabel('TCO ($/Year) in Millions')
    plt.xticks(rotation=90)
    # # Ensure the directory exists
    # output_dir = 'RFP App List_Analysis by Account Team v01 (1) _ Aflac\Master'
    # os.makedirs(output_dir, exist_ok=True)

    # Save the figure with a tight layout and extra padding for the legend
    plt.tight_layout(pad=9.0)

    # # Save the figure
    plt.savefig(os.path.join(output_dir, '2)Application_system_name_vs_TCO_$(Year).png'))
    plt.tight_layout()
    # plt.show()
    # 3)
    # Get the top 15 tech stacks
    top_15_tech_stacks = df_master['Tech Stack'].value_counts().nlargest(15).index

    # Replace tech stacks not in the top 15 with 'Others'
    df_master['Tech Stack'] = df_master['Tech Stack'].apply(lambda x: x if x in top_15_tech_stacks else 'Others')

    # Display the updated dataframe to verify
    print(df_master['Tech Stack'].value_counts())
    
# Get value counts for 'Tech Stack'
    tech_stack_counts = df_master['Tech Stack'].value_counts()

    # Use a color palette with distinct colors
    colors_tech_stack = sns.color_palette("tab20", n_colors=len(tech_stack_counts))  # tab20 palette ensures distinct colors

    # Plot the pie chart
    plt.figure(figsize=(12, 10))  # Increase figure size
    wedges, texts, autotexts = plt.pie(
        tech_stack_counts,
        labels=None,  # We'll add custom labels later
        colors=colors_tech_stack,
        startangle=140,
        autopct='',  # We'll add custom percentage and count labels
        pctdistance=0.85,
        textprops={'color': 'white', 'fontsize': 20}
    )

    # Add custom labels with percentage and count
    plt.legend(
        wedges,
        [f"{label} {100 * count / tech_stack_counts.sum():.1f}% ({count})" for label, count in tech_stack_counts.items()],
        title="Tech Stacks",
        loc="center left",
        bbox_to_anchor=(1.1, 0.5)  # Adjusted the position of the legend to add padding to the right
    )

    # Set title to just 'Tech Stack'
    plt.title("Tech Stack", fontsize=16, pad=20)

    # # Ensure the directory exists
    # output_dir = 'Tech_Stack_Distribution'
    # os.makedirs(output_dir, exist_ok=True)

    # Save the figure with a tight layout and extra padding for the legend
    plt.tight_layout(pad=7.0)

    # Save the figure
    plt.savefig(os.path.join(output_dir, '3)Tech_Stack_Distribution.png'))


    # 4)
    # Strip any leading or trailing spaces from column names
    df_master.columns = df_master.columns.str.strip()

    # Convert relevant columns to numeric, handling non-numeric data gracefully
    df_master['Annual Software Cost of App'] = pd.to_numeric(df_master['Annual Software Cost of App'], errors='coerce')
    df_master['Infrastructure Cost of App'] = pd.to_numeric(df_master['Infrastructure Cost of App'], errors='coerce')
    df_master['Labor Cost of App'] = pd.to_numeric(df_master['Labor Cost of App'], errors='coerce')

    # # Verify the changes
    # print(df_master[['Annual Software Cost of App', 'Infrastructure Cost of App', 'Labor Cost of App']].dtypes)
    
    # Selecting relevant columns
    df_analysis = df_master[['Team/Pod', 'Run', 'Grow', 'Transform']].copy()

    # Handling missing values (filling NaN values with 0)
    df_analysis.fillna(0, inplace=True)

    # Group by 'Team/Pod' and calculate the average of 'Run', 'Grow', 'Transform'
    df_grouped = df_analysis.groupby('Team/Pod', as_index=False).mean()

    # Calculate the total average of 'Run', 'Grow', 'Transform' for each team
    df_grouped['Total'] = df_grouped[['Run', 'Grow', 'Transform']].mean(axis=1)

    # Sorting by Total in descending order and selecting top 20 teams
    df_top20 = df_grouped.nlargest(10, 'Total')

    # Melting the DataFrame for individual bars of Run, Grow, and Transform
    df_melted = df_top20.melt(id_vars=['Team/Pod'], 
                            value_vars=['Run', 'Grow', 'Transform'], 
                            var_name='Category', 
                            value_name='Value')

    # Plotting the individual bars for Run, Grow, and Transform
    plt.figure(figsize=(14, 8))
    sns.barplot(data=df_melted, x='Team/Pod', y='Value', hue='Category', dodge=True, order=df_top20['Team/Pod'])

    plt.xticks(rotation=45, ha='right')
    plt.xlabel('Team/Pod')
    plt.ylabel('Average Percentage (%)')
    plt.title('Top 20 Teams: Run, Grow, Transform Average Analysis')
    plt.legend(title='Category')
    plt.tight_layout(pad=2.0)
    plt.tight_layout(pad=2.0)

    # # Save the figure
    plt.savefig(os.path.join(output_dir, '4)Run, Grow, Transform Analysis.png'))
    # 5)
    
    # Selecting relevant columns
    df_cost_analysis = df_master[['Application / system name', 
                                'Annual Software Cost of App', 
                                'Infrastructure Cost of App', 
                                'Labor Cost of App']].copy()
    df_cost_analysis[['Annual Software Cost of App', 
                                'Infrastructure Cost of App', 
                                'Labor Cost of App']]=df_cost_analysis[['Annual Software Cost of App', 
                                'Infrastructure Cost of App', 
                                'Labor Cost of App']]/ 1_000_000
    # Handling missing values
    df_cost_analysis.fillna(0, inplace=True)

    # Aggregating costs by application/system
    df_grouped = df_cost_analysis.groupby('Application / system name', as_index=False).sum()

    # Selecting top 50 applications by total cost
    df_grouped['Total Cost'] = df_grouped[['Annual Software Cost of App', 
                                        'Infrastructure Cost of App', 
                                        'Labor Cost of App']].sum(axis=1)
    df_top50 = df_grouped.nlargest(20, 'Total Cost')

    # Sorting by Total Cost in descending order
    df_top50 = df_top50.sort_values(by='Total Cost', ascending=False)

    # Melting the DataFrame for stacked bar plot
    df_melted = df_top50.melt(id_vars=['Application / system name'], 
                            value_vars=['Annual Software Cost of App', 
                                        'Infrastructure Cost of App', 
                                        'Labor Cost of App'], 
                            var_name='Cost Type', 
                            value_name='Value')

    # Plotting
    plt.figure(figsize=(14, 6))
    sns.barplot(data=df_melted, 
                x='Application / system name', 
                y='Value', 
                hue='Cost Type', 
                estimator=sum, 
                dodge=False, 
                order=df_top50['Application / system name'])  # Ensures descending order

    plt.xticks(rotation=45, ha='right')
    plt.xlabel('Application / System Name')
    plt.ylabel('Cost ($) (Millions)')  # Added unit of measurement
    plt.title('Top 50 Applications: Breakdown of Annual Software, Infrastructure, and Labor Costs')
    plt.legend(title='Cost Type')
    plt.tight_layout(pad=4.0)

    # # Save the figure
    plt.savefig(os.path.join(output_dir, '5)Annual Software Cost vs. Infrastructure Cost vs. Labor Cost.png'))
    plt.tight_layout()
    # 6)
        
    # Selecting relevant columns
    df_support_analysis = df_master[['Application / system name', 'FTE Supporting', 'Supplier Supporting']].copy()

    # Handling non-numeric values: Convert to numeric, coerce errors to NaN, and replace NaN with 0
    df_support_analysis['FTE Supporting'] = pd.to_numeric(df_support_analysis['FTE Supporting'], errors='coerce').fillna(0)
    df_support_analysis['Supplier Supporting'] = pd.to_numeric(df_support_analysis['Supplier Supporting'], errors='coerce').fillna(0)

    # Aggregating support counts by application/system
    df_grouped = df_support_analysis.groupby('Application / system name', as_index=False).sum()

    # Selecting top 10 applications based on total support
    df_grouped['Total Support'] = df_grouped[['FTE Supporting', 'Supplier Supporting']].sum(axis=1)
    df_top10 = df_grouped.nlargest(30, 'Total Support')

    # Melting the DataFrame for grouped bar plot
    df_melted = df_top10.melt(id_vars=['Application / system name'], 
                            value_vars=['FTE Supporting', 'Supplier Supporting'], 
                            var_name='Support Type', 
                            value_name='Count')

    # Plotting
    plt.figure(figsize=(14, 6))
    sns.barplot(data=df_melted, 
                x='Application / system name', 
                y='Count', 
                hue='Support Type', 
                estimator=sum, 
                dodge=True)  # Enables grouped bars

    plt.xticks(rotation=45, ha='right')
    plt.xlabel('Application / System Name')
    plt.ylabel('Support Count')
    plt.title('Comparison of FTE Supporting vs. Supplier Supporting')

    plt.legend(title='Support Type')
    plt.tight_layout(pad=2.0)

    # # Save the figure
    plt.savefig(os.path.join(output_dir, '6)FTE Supporting vs. Supplier Supporting.png'))
    plt.tight_layout()
    # 7)
    
    # Selecting relevant column
    df_ea_disposition = df_master[['EA Disposition of App']].copy()

    # Handling missing values
    df_ea_disposition.dropna(inplace=True)

    # Counting occurrences of each category
    ea_counts = df_ea_disposition['EA Disposition of App'].value_counts()

    # Create a gradient color palette from navy blue to coral
    colors = sns.color_palette("blend:coral,navy", n_colors=len(ea_counts))

    # Plot the pie chart
    plt.figure(figsize=(12, 10))  # Increase figure size
    wedges, texts, autotexts = plt.pie(
        ea_counts,
        labels=None,  # We'll add custom labels later
        colors=colors,
        startangle=140,
        autopct='',  # Custom percentage and count labels will be added in legend
        pctdistance=0.85,
        textprops={'color': 'white', 'fontsize': 20}
    )

    # Add a legend with the color palette and labels
    plt.legend(
        wedges,
        [f"{label} {100 * count / ea_counts.sum():.1f}% ({count})" for label, count in ea_counts.items()],
        title="EA Disposition of App",
        loc="center left",
        bbox_to_anchor=(1.1, 0.5)  # Adjusted position for better readability
    )

    # Set title
    plt.title("Distribution of EA Disposition of Applications", fontsize=16, pad=20)



    # Save the figure with a tight layout and extra padding for the legend
    plt.tight_layout(pad=9.0)

    # # Save the figure
    plt.savefig(os.path.join(output_dir, '7)ea_disposition_distribution.png'))

    # 8)
    
    # Group by 'Functional area name' or 'Team/Pod' and count 'Redundant Applications'
    redundant_count = df_master.groupby('Functional area name')['Redundant Applications'].value_counts().unstack(fill_value=0)

    # Alternatively, if you want to group by 'Team/Pod'
    # redundant_count = df_master.groupby('Team/Pod')['Redundant Applications'].value_counts().unstack(fill_value=0)

    # Plot the bar chart
    redundant_count.plot(kind='bar', stacked=True, figsize=(10, 6))

    # Customize the chart
    plt.title('Redundant Applications by Functional Area')
    plt.xlabel('Functional Area')
    plt.ylabel('Number of Redundant Applications')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout(pad=2.0)

    # # Save the figure
    plt.savefig(os.path.join(output_dir, '8)Redundant Applications.png'))
    plt.tight_layout()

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

def ticket_analyzer_master(binary_content):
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
    

    # Convert the output folder to base64 dictionary
    base64_files = folder_to_base64('Master')
    return base64_files

# # Example usage
# if __name__ == "__main__":
#     binary_content = b"..."  # Replace with actual binary base64 content
#     result = main(binary_content)
#     print(result)