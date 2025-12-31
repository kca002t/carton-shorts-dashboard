"""Carton Shorts Dashboard - Walmart Production Version

Streamlit app for Carton Shorts tracking with Wave analysis.
Deploy to Streamlit Cloud or run locally.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import io
import random

# Page config
st.set_page_config(
    page_title="Carton Shorts - Wave Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Walmart theme colors
WALMART_BLUE = "#0071ce"
WALMART_YELLOW = "#ffc220"
WALMART_DARK = "#041e42"

# Custom CSS
st.markdown(f"""
<style>
    .main {{background-color: #f5f5f5;}}
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {{
        font-size: 1.1rem;
        font-weight: 600;
    }}
    .metric-card {{
        background: white;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid {WALMART_BLUE};
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    .metric-value {{
        font-size: 2.5rem;
        font-weight: bold;
        color: {WALMART_DARK};
    }}
    .metric-label {{
        font-size: 1rem;
        color: #666;
        text-transform: uppercase;
    }}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_sample_data():
    """Generate sample data for demonstration"""
    dates = pd.date_range(end=datetime.now(), periods=100, freq='D')
    waves = ['Wave 1', 'Wave 2']
    
    data = []
    for date in dates:
        for wave in waves:
            n_records = random.randint(5, 20)
            for _ in range(n_records):
                data.append({
                    'Date': date,
                    'Wave': wave,
                    'SKU': f"SKU-{random.randint(1000, 9999)}",
                    'Item_Description': f"Item {random.randint(1, 100)}",
                    'Quantity': random.randint(1, 10),
                    'User': f"User{random.randint(1, 20)}",
                    'Reason': random.choice(['Missing', 'Damaged', 'Mispick', 'System Error']),
                    'Department': random.choice(['Electronics', 'Apparel', 'Grocery', 'Toys'])
                })
    
    return pd.DataFrame(data)

@st.cache_data
def process_uploaded_file(uploaded_file):
    """Process uploaded Excel/CSV file"""
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        
        # Try to parse date column
        date_cols = [col for col in df.columns if 'date' in col.lower()]
        if date_cols:
            df[date_cols[0]] = pd.to_datetime(df[date_cols[0]], errors='coerce')
            df = df.rename(columns={date_cols[0]: 'Date'})
        
        return df
    except Exception as e:
        st.error(f"Error reading file: {e}")
        return None

def create_kpi_cards(df):
    """Create KPI metric cards"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Shorts</div>
            <div class="metric-value">{len(df):,}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        unique_skus = df['SKU'].nunique() if 'SKU' in df.columns else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Unique SKUs</div>
            <div class="metric-value">{unique_skus:,}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        total_qty = df['Quantity'].sum() if 'Quantity' in df.columns else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Quantity</div>
            <div class="metric-value">{int(total_qty):,}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        date_range = ""
        if 'Date' in df.columns:
            min_date = df['Date'].min().strftime('%m/%d/%y')
            max_date = df['Date'].max().strftime('%m/%d/%y')
            date_range = f"{min_date} - {max_date}"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Date Range</div>
            <div class="metric-value" style="font-size: 1.5rem;">{date_range}</div>
        </div>
        """, unsafe_allow_html=True)

def create_trend_chart(df):
    """Create trend over time chart"""
    if 'Date' not in df.columns:
        st.warning("No date column found")
        return
    
    daily = df.groupby('Date').size().reset_index(name='Count')
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=daily['Date'],
        y=daily['Count'],
        mode='lines+markers',
        name='Daily Shorts',
        line=dict(color=WALMART_BLUE, width=3),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title='Daily Carton Shorts Trend',
        xaxis_title='Date',
        yaxis_title='Count',
        hovermode='x unified',
        template='plotly_white',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_wave_comparison(df):
    """Compare Wave 1 vs Wave 2"""
    if 'Wave' not in df.columns:
        st.info("No Wave column found in data")
        return
    
    wave_counts = df.groupby('Wave').size().reset_index(name='Count')
    
    fig = go.Figure(data=[
        go.Bar(
            x=wave_counts['Wave'],
            y=wave_counts['Count'],
            marker_color=[WALMART_BLUE, WALMART_YELLOW],
            text=wave_counts['Count'],
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title='Shorts by Wave',
        xaxis_title='Wave',
        yaxis_title='Count',
        template='plotly_white',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_top_items_chart(df, column, title, top_n=20):
    """Create top N items chart"""
    if column not in df.columns:
        st.info(f"No {column} column found")
        return
    
    top_items = df[column].value_counts().head(top_n).reset_index()
    top_items.columns = [column, 'Count']
    
    fig = px.bar(
        top_items,
        x='Count',
        y=column,
        orientation='h',
        title=title,
        color='Count',
        color_continuous_scale=[[0, WALMART_BLUE], [1, WALMART_YELLOW]]
    )
    
    fig.update_layout(
        showlegend=False,
        height=600,
        template='plotly_white'
    )
    
    st.plotly_chart(fig, use_container_width=True)

def main():
    # Header
    st.markdown(f"""
    <div style="background: linear-gradient(90deg, {WALMART_DARK} 0%, {WALMART_BLUE} 100%); 
                padding: 30px; border-radius: 10px; margin-bottom: 30px;">
        <h1 style="color: white; margin: 0;">📦 Carton Shorts - Wave Dashboard</h1>
        <p style="color: {WALMART_YELLOW}; margin: 10px 0 0 0; font-size: 1.2rem;">Real-time tracking and analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🏪 Walmart DC6029")
        st.markdown("---")
        
        st.header("Data Source")
        data_source = st.radio(
            "Select data source:",
            ["Upload File", "Use Sample Data"]
        )
        
        df = None
        
        if data_source == "Upload File":
            uploaded_file = st.file_uploader(
                "Upload Excel or CSV file",
                type=['xlsx', 'xlsm', 'csv'],
                help="Upload your carton shorts data file"
            )
            
            if uploaded_file:
                df = process_uploaded_file(uploaded_file)
                if df is not None:
                    st.success(f"✅ Loaded {len(df):,} records")
        else:
            df = load_sample_data()
            st.info(f"📊 Using sample data ({len(df):,} records)")
        
        if df is not None:
            st.markdown("---")
            st.header("Filters")
            
            # Date filter
            if 'Date' in df.columns:
                min_date = df['Date'].min().date()
                max_date = df['Date'].max().date()
                
                date_range = st.date_input(
                    "Date Range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date
                )
                
                if len(date_range) == 2:
                    df = df[(df['Date'].dt.date >= date_range[0]) & 
                           (df['Date'].dt.date <= date_range[1])]
            
            # Wave filter
            if 'Wave' in df.columns:
                waves = st.multiselect(
                    "Wave",
                    options=sorted(df['Wave'].unique()),
                    default=sorted(df['Wave'].unique())
                )
                if waves:
                    df = df[df['Wave'].isin(waves)]
            
            # Export options
            st.markdown("---")
            st.header("Export")
            
            # CSV export
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"carton_shorts_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
            
            # Excel export
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Carton Shorts')
            
            st.download_button(
                label="📥 Download Excel",
                data=buffer.getvalue(),
                file_name=f"carton_shorts_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    
    # Main content
    if df is None or len(df) == 0:
        st.info("👈 Upload a file or select sample data to get started")
        return
    
    # KPI Cards
    create_kpi_cards(df)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Trends", "⚖️ Wave Analysis", "🔍 Top Items", "📊 Data Table"])
    
    with tab1:
        st.header("Trends Over Time")
        create_trend_chart(df)
        
        # Additional metrics
        col1, col2 = st.columns(2)
        
        with col1:
            if 'Date' in df.columns:
                daily_avg = df.groupby('Date').size().mean()
                st.metric("Daily Average", f"{daily_avg:.1f}")
        
        with col2:
            if 'Quantity' in df.columns:
                avg_qty = df['Quantity'].mean()
                st.metric("Avg Quantity per Short", f"{avg_qty:.1f}")
    
    with tab2:
        st.header("Wave Comparison")
        create_wave_comparison(df)
        
        if 'Wave' in df.columns and 'Date' in df.columns:
            # Wave trend over time
            wave_daily = df.groupby(['Date', 'Wave']).size().reset_index(name='Count')
            
            fig = px.line(
                wave_daily,
                x='Date',
                y='Count',
                color='Wave',
                title='Wave Trends Over Time',
                color_discrete_sequence=[WALMART_BLUE, WALMART_YELLOW]
            )
            
            fig.update_layout(
                template='plotly_white',
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.header("Top Items Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            create_top_items_chart(df, 'SKU', 'Top 20 SKUs by Shorts Count')
        
        with col2:
            create_top_items_chart(df, 'User', 'Top 20 Users by Shorts Count')
    
    with tab4:
        st.header("Data Table")
        
        # Search
        search = st.text_input("🔍 Search in table", "")
        
        display_df = df.copy()
        if search:
            mask = display_df.astype(str).apply(
                lambda x: x.str.contains(search, case=False, na=False)
            ).any(axis=1)
            display_df = display_df[mask]
        
        st.dataframe(
            display_df,
            use_container_width=True,
            height=600
        )
        
        st.caption(f"Showing {len(display_df):,} of {len(df):,} records")

if __name__ == "__main__":
    main()
