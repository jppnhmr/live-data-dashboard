import pandas as pd
import numpy as np

import csv

DATA_CSV = 'historical_brent_crude_oil.csv'

def clean_csv(csv_file):
    '''
    Remove Volume column.
    Save CSV.
    '''
    data = {}

    with open(csv_file, "r") as f:
        headers = f.readline().strip().split(',')
        header_count = len(headers)
        for header in headers:
            if header != 'Volume':
                data[header] = []

        line_num = 1
        for line in f:
            values = line.strip().split(',')

            # Check for extra value
            if len(values) != header_count:
                # Assume the problem is Volume value being: '12,900'
                date = values[6]
                values[4] = date
            else:
                # Remove Volume, move up Date
                date = values[5]
                values[4] = date

            for i, col in enumerate(data.keys()):
                data[col].append(values[i])

            line_num += 1

        f.close()

    # Ensure all lists are the same length
    num_rows = len(data['Open'])
    for col in data.keys():
        if len(data[col]) != num_rows:
            print(f"ERROR - not all columns have the same rows: {col}")
            exit()

    headers = data.keys()

    with open(f"clean_{csv_file}", "w", newline='') as f:
        writer = csv.writer(f)

        writer.writerow(headers)

        for row in range(num_rows):
            row = [data[col][row] for col in headers]
            writer.writerow(row)

        f.close()

    print("Data Cleaning Successful!")
    return f'clean_{csv_file}'

def interpolate_csv(csv_file):
    data = {}

    # Get data from CSV
    with open(csv_file, "r") as f:
        headers = f.readline().strip().split(',')
        header_count = len(headers)
        for header in headers:
            data[header] = []

        for line in f:
            values = line.strip().split(',')

            for i, col in enumerate(data.keys()):          
                data[col].append(values[i])

        f.close()

    df = pd.DataFrame(data)

    # Convert cols to floats and date
    df['Open'] = pd.to_numeric(df['Open'], errors='coerce')
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    df['High'] = pd.to_numeric(df['High'], errors='coerce')
    df['Low'] = pd.to_numeric(df['Low'], errors='coerce')
    df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%y') # mm/dd/yy

    # Apply Linear Interpolation
    for col in df.columns:
        if df[col].dtype != 'datetime64[ns]':

            # Replace 0.0 with NaN (so they get interpolated)
            df[col] = df[col].replace(0.0, np.nan)

            df[col] = df[col].interpolate(method='linear')

            df[col] = df[col].round(2) 

    df.to_csv(f'interpolated_{csv_file}', index=False)

    print(f"Data Interpolation Successful! Saved to interpolated_{csv_file}")
    return f'interpolated_{csv_file}'

if __name__ == "__main__":

    input_csv = DATA_CSV
    print(f"Reading data from {input_csv} ...")

    clean_file = clean_csv(input_csv)
    
    interp_file = interpolate_csv(clean_file)