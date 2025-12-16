import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

# Page Config - Premium feel
st.set_page_config(
    page_title="Coworking Market Intelligence",
    page_icon="🏢",
    layout="wide"
)

# Styling for "Premium Design"
st.markdown("""
    <style>
    .main {
        background-color: #f0f2f6; 
    }
    /* Force text color for metrics because we are forcing a white background */
    [data-testid="stMetric"] {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box_shadow: 0 2px 4px rgba(0,0,0,0.1);
        border: 1px solid #e0e0e0;
    }
    [data-testid="stMetric"] label {
        color: #666666 !important; /* Label color */
    }
    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #1f1f1f !important; /* Value color */
    }
    h1, h2, h3 {
        color: #0e1117;
        font-family: 'Inter', sans-serif;
    }
    </style>
""", unsafe_allow_html=True)

DB_NAME = 'market_intelligence.db'

def get_data():
    """Fetches data from the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    query = "SELECT * FROM competitor_metrics"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def main():
    st.title("🏢 Coworking Market Intelligence Tracker")
    st.markdown("### Strategic Insights & Competitor Benchmarking")
    
    # Load Data
    try:
        df = get_data()
        if df.empty:
            st.warning("No data found in database. Please run the ETL script first.")
            return
            
        # Basic Transformations for Display
        df['price_per_month'] = pd.to_numeric(df['price_per_month'])
        df['location_score'] = pd.to_numeric(df['location_score'])
        
        # KPI Section
        col1, col2, col3, col4 = st.columns(4)
        
        avg_price = df['price_per_month'].mean()
        top_competitor = df.loc[df['location_score'].idxmax()]['competitor_name']
        avg_score = df['location_score'].mean()
        total_competitors = len(df)
        
        col1.metric("Average Price", f"₹{avg_price:,.0f}")
        col2.metric("Market Leader (Location)", top_competitor)
        col3.metric("Avg Location Score", f"{avg_score:.1f}/5.0")
        col4.metric("Competitors Tracked", total_competitors)
        
        st.markdown("---")
        
        # Charts Section
        c1, c2 = st.columns(2)
        
        with c1:
            st.subheader("Price Comparison")
            # Bar Chart: Price by Competitor
            fig, ax = plt.subplots(figsize=(10, 5))
            colors = ['#4e73df' if x < avg_price else '#e74a3b' for x in df['price_per_month']]
            ax.bar(df['competitor_name'], df['price_per_month'], color=colors)
            ax.set_ylabel("Price Per Month (₹)")
            ax.set_title("Competitor Pricing Strategy")
            plt.xticks(rotation=45)
            st.pyplot(fig)
            st.caption("Blue: Below Market Avg | Red: Above Market Avg")
            
        with c2:
            st.subheader("Value Map: Price vs. Location")
            # Scatter Plot: Price vs Location Score
            fig2, ax2 = plt.subplots(figsize=(10, 5))
            scatter = ax2.scatter(df['price_per_month'], df['location_score'], 
                                  s=df['amenities_count']*20, alpha=0.6, c='#1cc88a')
            
            # Label points
            for i, txt in enumerate(df['competitor_name']):
                ax2.annotate(txt, (df['price_per_month'].iloc[i], df['location_score'].iloc[i]))
                
            ax2.set_xlabel("Price Per Month (₹)")
            ax2.set_ylabel("Location Score (1-5)")
            ax2.set_title("Market Positioning (Size = Amenities Count)")
            ax2.grid(True, linestyle='--', alpha=0.3)
            st.pyplot(fig2)

        # Raw Data View
        with st.expander("Values - Raw Data"):
            st.dataframe(df.style.highlight_max(axis=0, color='lightgreen'))
            
        # Download Button
        csv = df.to_csv(index=False)
        st.download_button(
            label="Download Report as CSV",
            data=csv,
            file_name='market_intelligence_report.csv',
            mime='text/csv',
        )

    except Exception as e:
        st.error(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
