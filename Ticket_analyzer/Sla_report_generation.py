import os
import pandas as pd
import matplotlib.pyplot as plt

def process_and_save_df(df, name):
    # Create the folder with the name_sla_report if it doesn't exist
    # Check if 'Created' and 'Resolved' columns exist
    if 'Created' in df.columns and 'Resolved' in df.columns:
        folder_name = f"{name}_sla_report"
        if not os.path.exists(folder_name):
            os.makedirs(folder_name)

        # Convert 'Created' and 'Resolved' columns to datetime
        df['Created'] = pd.to_datetime(df['Created'])
        df['Resolved'] = pd.to_datetime(df['Resolved'])

        # Calculate resolved time in seconds
        df['Resolved_Time_Seconds'] = (df['Resolved'] - df['Created']).dt.total_seconds()

        # Group by Category and calculate min, max, and avg resolved time (convert to hours)
        category_stats = df.groupby('Category')['Resolved_Time_Seconds'].agg(['min', 'max', 'mean']).reset_index()
        category_stats[['min', 'max', 'mean']] = category_stats[['min', 'max', 'mean']] / 3600  # Convert to hours

        # Rename columns
        category_stats.rename(columns={'min': 'Min Resolved Time (Hours)', 
                                       'max': 'Max Resolved Time (Hours)', 
                                       'mean': 'Avg Resolved Time (Hours)'}, inplace=True)

        # Sort DataFrame in descending order based on Avg Resolved Time
        category_stats_sorted = category_stats.sort_values(by='Avg Resolved Time (Hours)', ascending=False)
        category_stats_sorted = category_stats_sorted.round(4)

        # Function to add value labels on top of bars
        def add_value_labels(ax):
            for bar in ax.patches:
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(), 
                        f'{bar.get_height():.2f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

        # Plot Maximum Resolved Time
        plt.figure(figsize=(8, 5))
        ax = plt.bar(category_stats_sorted['Category'], category_stats_sorted['Max Resolved Time (Hours)'], color='salmon')
        plt.xlabel('Category')
        plt.ylabel('Maximum Resolved Time (Hours)')
        plt.title(f'Maximum Resolved Time by Category - {name}')
        plt.xticks(rotation=45)
        add_value_labels(plt.gca())  # Add labels on top of bars
        plt.tight_layout()
        plt.savefig(f'{folder_name}/Max_Resolved_Time_{name}.png')  # Save the plot
        plt.close()

        # Plot Minimum Resolved Time
        plt.figure(figsize=(8, 5))
        ax = plt.bar(category_stats_sorted['Category'], category_stats_sorted['Min Resolved Time (Hours)'], color='skyblue')
        plt.xlabel('Category')
        plt.ylabel('Minimum Resolved Time (Hours)')
        plt.title(f'Minimum Resolved Time by Category - {name}')
        plt.xticks(rotation=45)
        add_value_labels(plt.gca())  # Add labels on top of bars
        plt.tight_layout()
        plt.savefig(f'{folder_name}/Min_Resolved_Time_{name}.png')  # Save the plot
        plt.close()

        # Plot Average Resolved Time
        plt.figure(figsize=(8, 5))
        ax = plt.bar(category_stats_sorted['Category'], category_stats_sorted['Avg Resolved Time (Hours)'], color='lightgreen')
        plt.xlabel('Category')
        plt.ylabel('Average Resolved Time (Hours)')
        plt.title(f'Average Resolved Time by Category - {name}')
        plt.xticks(rotation=45)
        add_value_labels(plt.gca())  # Add labels on top of bars
        plt.tight_layout()
        plt.savefig(f'{folder_name}/Avg_Resolved_Time_{name}.png')  # Save the plot
        plt.close()

        # Calculate the number of reopened entries (non-NaN in 'Last reopened by')
        reopened_count = df['Last reopened by'].notna().sum()

        # Calculate total number of entries
        total_count = df.shape[0]

        # Calculate the percentage of reopened entries
        reopened_percentage = (reopened_count / total_count) * 100

        # Create a DataFrame with the results
        reopen_stats = pd.DataFrame({
            'Total Records': [total_count],
            'Reopened Entries': [reopened_count],
            'Reopened Percentage (%)': [reopened_percentage]
        })

        # Create a new Excel file and write the two DataFrames into different sheets
        excel_filename = f'{folder_name}/sla_report_{name}.xlsx'
        with pd.ExcelWriter(excel_filename) as writer:
            reopen_stats.to_excel(writer, sheet_name='Reopen Stats', index=False)
            category_stats_sorted.to_excel(writer, sheet_name='Category Stats', index=False)

        # Display confirmation
        print(f"DataFrames saved to '{excel_filename}' in different sheets.")
        return folder_name
    else:
        return "0"
