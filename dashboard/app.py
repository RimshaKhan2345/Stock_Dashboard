import streamlit as st
import pandas as pd
import plotly.express as px
from data_merge import load_and_merge_datasets, get_sample_data

# Page configuration
st.set_page_config(page_title="Stock Market Dashboard", layout="wide")
st.title("📈 Stock Market Dashboard")
st.markdown("Compare stock performance from multiple datasets.")

# -------------------------------
# Load data
# -------------------------------
@st.cache_data
def load_data():
    # Specify your CSV files and their source names
    # Replace these paths with your actual files inside 'data/' folder
    file_paths = [
        "data/nasdaq_stocks.csv",
        "data/sp500_stocks.csv"
    ]
    source_names = ["kaggle_nasdaq", "kaggle_sp500"]
    
    try:
        df = load_and_merge_datasets(file_paths, source_names)
        st.success(f"✅ Loaded {len(df)} rows from {len(file_paths)} datasets.")
    except (FileNotFoundError, KeyError) as e:
        st.warning(f"Could not load real CSV files: {e}")
        st.info("Using sample data for demonstration. Please replace with your own CSV files.")
        df = get_sample_data()
    
    return df

df = load_data()

# -------------------------------
# Sidebar filters
# -------------------------------
st.sidebar.header("🔍 Filters")

# Get list of unique symbols (stocks)
symbols = sorted(df['symbol'].unique())
selected_symbols = st.sidebar.multiselect(
    "Select stocks to compare",
    options=symbols,
    default=symbols[:2] if len(symbols) >= 2 else symbols
)

# Date range filter
min_date = df['date'].min()
max_date = df['date'].max()
start_date, end_date = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Filter data based on selections
mask = (df['symbol'].isin(selected_symbols)) & (df['date'] >= pd.to_datetime(start_date)) & (df['date'] <= pd.to_datetime(end_date))
filtered_df = df.loc[mask].copy()

# -------------------------------
# Main dashboard
# -------------------------------
if filtered_df.empty:
    st.warning("No data available for the selected filters. Try a different date range or stocks.")
else:
    # --- Line chart: Closing price over time ---
    st.subheader("📉 Closing Price Comparison")
    fig_line = px.line(
        filtered_df,
        x='date',
        y='close',
        color='symbol',
        title="Stock Closing Prices",
        labels={'close': 'Closing Price (USD)', 'date': 'Date', 'symbol': 'Stock'}
    )
    st.plotly_chart(fig_line, use_container_width=True)
    
    # --- Bar chart: Average volume per stock ---
    st.subheader("📊 Average Trading Volume")
    volume_df = filtered_df.groupby('symbol')['volume'].mean().reset_index()
    fig_bar = px.bar(
        volume_df,
        x='symbol',
        y='volume',
        title="Average Daily Volume",
        labels={'volume': 'Avg Volume', 'symbol': 'Stock'},
        color='symbol'
    )
    st.plotly_chart(fig_bar, use_container_width=True)
    
    # --- Data source breakdown (if multiple sources) ---
    if 'source' in filtered_df.columns and len(filtered_df['source'].unique()) > 1:
        st.subheader("📁 Data Source Distribution")
        source_counts = filtered_df['source'].value_counts().reset_index()
        source_counts.columns = ['Source', 'Number of Rows']
        fig_pie = px.pie(source_counts, names='Source', values='Number of Rows', title="Rows per Source")
        st.plotly_chart(fig_pie, use_container_width=True)
    
    # --- Raw data preview (expandable) ---
    with st.expander("🔎 View raw data"):
        st.dataframe(filtered_df.sort_values(['symbol', 'date']))
    
    # --- Performance metrics ---
    st.subheader("📈 Performance Metrics (selected period)")
    metrics = filtered_df.groupby('symbol').agg(
        Start_Price=('close', 'first'),
        End_Price=('close', 'last'),
        Min_Price=('close', 'min'),
        Max_Price=('close', 'max'),
        Avg_Volume=('volume', 'mean')
    ).reset_index()
    metrics['Return (%)'] = ((metrics['End_Price'] - metrics['Start_Price']) / metrics['Start_Price']) * 100
    metrics['Return (%)'] = metrics['Return (%)'].round(2)
    st.dataframe(metrics.style.format({
        'Start_Price': '${:.2f}',
        'End_Price': '${:.2f}',
        'Min_Price': '${:.2f}',
        'Max_Price': '${:.2f}',
        'Avg_Volume': '{:,.0f}'
    }))