import pandas as pd
def load_and_merge_datasets(file_paths, source_names):
    """
    Load multiple CSV files, add a 'source' column to each, and merge them.
    
    Parameters:
    - file_paths: list of strings, paths to CSV files (e.g., ['data/stocks1.csv', 'data/stocks2.csv'])
    - source_names: list of strings, source names for each dataset (e.g., ['kaggle_nasdaq', 'kaggle_sp500'])
    
    Returns:
    - merged_df: pandas DataFrame with all data combined
    """
    if len(file_paths) != len(source_names):
        raise ValueError("file_paths and source_names must have the same length")
    
    dfs = []
    for path, src in zip(file_paths, source_names):
        try:
            df = pd.read_csv(path)
            # Add source column
            df['source'] = src
            dfs.append(df)
            print(f"Loaded {path} with {len(df)} rows")
        except FileNotFoundError:
            print(f"Warning: {path} not found. Skipping.")
    
    if not dfs:
        raise FileNotFoundError("No valid dataset files found.")
    
    # Merge all DataFrames (concatenate rows)
    merged_df = pd.concat(dfs, axis=0, ignore_index=True)
    
    # Standardize column names (lowercase, remove spaces)
    merged_df.columns = merged_df.columns.str.lower().str.strip()
    
    # Ensure 'date' column is datetime
    if 'date' in merged_df.columns:
        merged_df['date'] = pd.to_datetime(merged_df['date'])
    elif 'timestamp' in merged_df.columns:
        merged_df['date'] = pd.to_datetime(merged_df['timestamp'])
    
    # Drop rows with missing essential columns
    required_cols = ['date', 'close', 'symbol']  # adjust if your CSV uses 'ticker' or 'stock'
    for col in required_cols:
        if col not in merged_df.columns:
            # Try common alternatives
            if col == 'symbol' and 'ticker' in merged_df.columns:
                merged_df.rename(columns={'ticker': 'symbol'}, inplace=True)
            elif col == 'close' and 'adj close' in merged_df.columns:
                merged_df.rename(columns={'adj close': 'close'}, inplace=True)
    
    # Final check
    for col in required_cols:
        if col not in merged_df.columns:
            raise KeyError(f"Required column '{col}' not found in data. Available: {list(merged_df.columns)}")
    
    return merged_df

# Optional: If you want to use sample data (for testing without real CSVs)
def get_sample_data():
    """Returns a sample merged DataFrame for demonstration."""
    import numpy as np
    dates = pd.date_range('2023-01-01', '2023-12-31')
    symbols = ['AAPL', 'GOOGL']
    data = []
    for sym in symbols:
        for date in dates:
            close = np.random.uniform(100, 200) if sym == 'AAPL' else np.random.uniform(2000, 3000)
            data.append({'date': date, 'symbol': sym, 'close': close, 'volume': np.random.randint(1e6, 1e7), 'source': 'sample'})
    return pd.DataFrame(data)