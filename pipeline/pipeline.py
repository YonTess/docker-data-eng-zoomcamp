# Import sys module to access command-line arguments
import sys
# Import pandas library for data manipulation and analysis
import pandas as pd

# Print all command-line arguments passed to the script
print("arguments", sys.argv)

# Extract the first command-line argument and convert it to an integer (representing the month)
month = int(sys.argv[1])

# Create a simple DataFrame with two columns 'A' and 'B' and two rows of data
df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
# Display the first few rows of the DataFrame
print(df.head())

# Export the DataFrame to a Parquet file with the month number in the filename
df.to_parquet(f"output_{month}.parquet")
# Print a confirmation message with the month value
print(f'hello pipeline, month={month}')