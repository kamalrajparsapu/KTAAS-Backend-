import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
from openpyxl.drawing.image import Image
import os
from matplotlib.ticker import MaxNLocator

def save_distribution_plots(df, name):
    # Create a folder to save the plots and Excel file
    if 'Created' in df.columns:
        folder_name = f"{name}_distributions"
        if not os.path.exists(folder_name):
            os.makedirs(folder_name)

        # Ensure 'Created' is in datetime format
        df['Created'] = pd.to_datetime(df['Created'])

        # Compute daily distribution
        daily_distribution = df.groupby(df['Created'].dt.date).size().reset_index(name='Count')
        daily_distribution.columns = ['Date', 'Count']

        # Compute weekly distribution
        # Compute weekly distribution
        weekly_distribution = df.groupby([df['Created'].dt.isocalendar().year, df['Created'].dt.isocalendar().week]).size().reset_index(name='Count')

        # Rename columns
        weekly_distribution.columns = ['Year', 'Week', 'Count']

        # Convert 'Year' and 'Week' into the start of the week (Monday)
        weekly_distribution['Week'] = weekly_distribution.apply(lambda row: pd.to_datetime(f'{row.Year}-W{row.Week}-1', format='%G-W%V-%u'), axis=1)
        weekly_distribution.drop(columns=['Year'], inplace=True)
        weekly_distribution['Week'] = weekly_distribution['Week'].apply(lambda x: x.date())

        # Convert 'Year' and 'Week' into the start of the week (Monday)
        # Compute weekly distribution and count per hour
        df['Year'] = df['Created'].dt.isocalendar().year
        df['Week'] = df['Created'].dt.isocalendar().week
        df['Hour'] = df['Created'].dt.hour

        # Group by Year, Week, and Hour to get the count of records for each hour of the week
        weekly_distribution1 = df.groupby(['Year', 'Week', 'Hour']).size().reset_index(name='Count')

        # Pivot the table to have hours (0-23) as columns
        weekly_distribution_pivot = weekly_distribution1.pivot_table(index=['Year', 'Week'], columns='Hour', values='Count', fill_value=0)

        # Flatten the column names and reset the index
        weekly_distribution_pivot.columns = [f'Hr_{col}' for col in weekly_distribution_pivot.columns]
        weekly_distribution_pivot.reset_index(inplace=True)

        # Create a column for the start of the week (Monday)
        weekly_distribution_pivot['Week'] = weekly_distribution_pivot.apply(
            lambda row: pd.to_datetime(f'{row["Year"]}-W{row["Week"]}-1', format='%G-W%V-%u').date(), axis=1
        )

        # Drop the 'Year' column (since it's no longer needed)
        weekly_distribution_pivot.drop(columns=['Year'], inplace=True)

        # Reorder columns to place 'Week' at the beginning
        cols = ['Week'] + [col for col in weekly_distribution_pivot.columns if col != 'Week']
        weekly_distribution_pivot = weekly_distribution_pivot[cols]

        # Calculate the total count for each week (sum across all hours)
        weekly_distribution_pivot['Total'] = weekly_distribution_pivot.iloc[:, 1:].sum(axis=1)

        # Compute monthly distribution
        # Compute monthly distribution
        monthly_distribution = df.groupby(df['Created'].dt.to_period('M')).size().reset_index(name='Count')

        monthly_distribution['Created'] = monthly_distribution['Created'].dt.to_timestamp().dt.strftime('%B %Y')

        monthly_distribution.columns = ['Month', 'Count']

        # Compute yearly distribution
        yearly_distribution = df.groupby(df['Created'].dt.year).size().reset_index(name='Count')
        yearly_distribution.columns = ['Year', 'Count']

        # Compute hourly distribution
        hourly_distribution = df.groupby(df['Created'].dt.hour).size().reset_index(name='Count')
        hourly_distribution.columns = ['Hour', 'Count']

        # Save the dataframes to Excel
        excel_file = os.path.join(folder_name, f"{name}_ticket_distribution.xlsx")
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            daily_distribution.to_excel(writer, sheet_name='Day', index=False)
            weekly_distribution.to_excel(writer, sheet_name='Week', index=False)
            weekly_distribution_pivot.to_excel(writer, sheet_name='Week_by_hr', index=False)
            monthly_distribution.to_excel(writer, sheet_name='Month', index=False)
            yearly_distribution.to_excel(writer, sheet_name='Year', index=False)
            hourly_distribution.to_excel(writer, sheet_name='Hourly', index=False)

        # Create plots and save them
        plot_titles = {
            "daily_distribution": "Daily Ticket Distribution",
            "weekly_distribution": "Weekly Ticket Distribution",
            "monthly_distribution": "Monthly Ticket Distribution",
            "yearly_distribution": "Yearly Ticket Distribution",
            "hourly_distribution": "24-Hour Ticket Distribution",
            "weekly_heatmap": "Advanced Weekly Distribution of Records by Hour",
            "weekly_facet": "Weekly Distribution by Hour"
        }

        # Plot Daily Distribution
        daily_distribution1=daily_distribution.copy()
        # Assuming 'daily_distribution' is a DataFrame with a 'Date' column and 'Count' column
        # Convert the 'Date' column to datetime if it's not already
        daily_distribution1['Date'] = pd.to_datetime(daily_distribution1['Date'])

        # Extract month and year from the 'Date' to use as a single label
        daily_distribution1['Month_Year'] = daily_distribution1['Date'].dt.to_period('M')

        # Create a new 'Month' column to get the month names
        daily_distribution1['Month'] = daily_distribution1['Date'].dt.strftime('%B')

        # Plot the daily distribution of tickets
        plt.figure(figsize=(12, 6))
        sns.barplot(x='Date', y='Count', data=daily_distribution1, palette='viridis')

        # Get unique months and their corresponding labels (with year)
        month_ticks = daily_distribution1['Date'].dt.to_period('M').unique()
        month_labels = [month.strftime('%B %Y') for month in month_ticks]

        # Adjust the x-ticks to place the labels in the center of each month's group of bars
        month_starts = [daily_distribution1[daily_distribution1['Date'].dt.to_period('M') == month].index[0] for month in month_ticks]
        month_ends = [daily_distribution1[daily_distribution1['Date'].dt.to_period('M') == month].index[-1] for month in month_ticks]
        month_midpoints = [(start + end) // 2 for start, end in zip(month_starts, month_ends)]

        # Now use AutoDateLocator and AutoDateFormatter to properly format date axis labels
        plt.gca().xaxis.set_major_locator(mdates.MonthLocator())  # Monthly intervals
        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%B %Y'))  # Strip the time component

        # Set x-ticks positions to the midpoints of each month group
        plt.xticks(ticks=month_midpoints, labels=month_labels, rotation=45)

        # Add vertical lines to separate months
        for month_end in month_ends[:-1]:  # Exclude the last month end
            plt.axvline(x=month_end + 0.5, color='gray', linestyle='--', linewidth=1)

        plt.title(f'{name} Daily Distribution with Monthly Gaps')
        plt.xlabel('Month-Year')
        plt.ylabel('Number of Tickets')
        plt.tight_layout()
        daily_plot_path = os.path.join(folder_name, f"{name}_daily_distribution.png")
        plt.savefig(daily_plot_path)
        plt.close()

        # Plot Weekly Distribution
        plt.figure(figsize=(10, 6))
        sns.barplot(x='Week', y='Count', data=weekly_distribution, palette='magma')
        
        plt.title(f'{name} Weekly Distribution')
        plt.xlabel('Week ')
        plt.ylabel('Number of Tickets')
        plt.xticks(rotation=90)
        plt.tight_layout()
        weekly_plot_path = os.path.join(folder_name, f"{name}_weekly_distribution.png")
        plt.savefig(weekly_plot_path)
        plt.close()

        # Plot Monthly Distribution
        plt.figure(figsize=(10, 6))
        sns.barplot(x='Month', y='Count', data=monthly_distribution, palette='plasma')
        plt.title(f'{name} Monthly Distribution')
        plt.xlabel('Month')
        plt.ylabel('Number of Tickets')
        plt.xticks(rotation=0)
        plt.tight_layout()
        monthly_plot_path = os.path.join(folder_name, f"{name}_monthly_distribution.png")
        plt.savefig(monthly_plot_path)
        plt.close()

        # Plot Yearly Distribution
        plt.figure(figsize=(10, 6))
        sns.barplot(x='Year', y='Count', data=yearly_distribution, palette='inferno')
        plt.title(f'{name} Yearly Distribution')
        plt.xlabel('Year')
        plt.ylabel('Number of Tickets')
        plt.tight_layout()
        yearly_plot_path = os.path.join(folder_name, f"{name}_yearly_distribution.png")
        plt.savefig(yearly_plot_path)
        plt.close()

        # Plot Hourly Distribution
        plt.figure(figsize=(10, 6))
        sns.barplot(x='Hour', y='Count', data=hourly_distribution, palette='coolwarm')
        plt.title(f'{name} 24-Hour Distribution')
        plt.xlabel('Hour of the Day')
        plt.ylabel('Number of Tickets')
        plt.xticks(range(0, 24))
        plt.tight_layout()
        hourly_plot_path = os.path.join(folder_name, f"{name}_hourly_distribution.png")
        plt.savefig(hourly_plot_path)
        plt.close()

        # Plot Weekly Heatmap
        # Set up the data for the heatmap
        heatmap_data = weekly_distribution_pivot.set_index('Week').drop(columns='Total').transpose()


        # Set the aesthetic style of the plots
        sns.set(style="whitegrid", palette="muted")

        # Create a more advanced heatmap with customization
        plt.figure(figsize=(16, 9))
        sns.heatmap(heatmap_data, 
                    cmap='plasma',  # Custom color map
                    annot=True,  # Show the actual values
                    fmt='d',  # Integer format
                    linewidths=0,  # Linewidth between cells
                    linecolor='white',  # Line color between cells
                    cbar_kws={'label': 'Record Count'},  # Color bar label
                    vmin=0, vmax=heatmap_data.max().max())  # Setting color bar limits

        # Add labels and title
        plt.xlabel('Hour of Day', fontsize=14)
        plt.ylabel('Week', fontsize=14)
        plt.title(f'{name} Weekly Distribution of Records by Hour', fontsize=16)
        plt.xticks(rotation=90, fontsize=10)
        plt.yticks(fontsize=12)

        plt.tight_layout()
        heatmap_plot_path = os.path.join(folder_name, f"{name}_weekly_heatmap.png")
        plt.savefig(heatmap_plot_path)
        plt.close()

        # Plot Weekly Facet Distribution
        # Melt the data for FacetGrid compatibility
        melted_data = weekly_distribution_pivot.set_index('Week').drop(columns='Total').reset_index().melt(id_vars='Week', var_name='Hour', value_name='Count')

        # Set up a FacetGrid to show records by hour for each week
        g = sns.FacetGrid(melted_data, col="Week", col_wrap=4, height=4, aspect=1.5)

        # Map a barplot to each facet
        g.map(sns.barplot, 'Hour', 'Count', palette='plasma', edgecolor='black')

        # Add titles and labels
        g.set_axis_labels('Hour of Day', 'Record Count')
        g.set_titles('Week {col_name}')

        # Adjust the x-ticks and set them to range from 0 to 23 for each subplot
        for ax in g.axes.flat:
            ax.set_xticks(range(0, 24))  # Set x-ticks to be from 0 to 23
            ax.set_xticklabels(range(0, 24))  # Set the labels as 0 to 23
            ax.xaxis.set_major_locator(MaxNLocator(integer=True))  # Ensure integer ticks

        # Adjust layout
        plt.subplots_adjust(top=0.9)
        g.fig.suptitle('Weekly Distribution by Hour', fontsize=16)
        facet_plot_path = os.path.join(folder_name, f"{name}_weekly_facet_distribution.png")
        plt.savefig(facet_plot_path)
        plt.close()
        return folder_name
    else:
        return "0"


