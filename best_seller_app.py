import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime
import io

# Set page configuration
st.set_page_config(
    page_title="🏆 Best Seller Analytics Dashboard",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .insight-box {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .stSelectbox > div > div > select {
        background-color: #f0f2f6;
    }
</style>
""", unsafe_allow_html=True)

def load_sample_data():
    """Generate sample chocolate sales data"""
    np.random.seed(42)
    
    products = ['Dark Chocolate', 'Milk Chocolate', 'White Chocolate', 'Truffle', 'Caramel Chocolate']
    regions = ['North', 'South', 'East', 'West', 'Central']
    months = ['January', 'February', 'March', 'April', 'May', 'June', 
              'July', 'August', 'September', 'October', 'November', 'December']
    
    data = []
    for i in range(300):
        date = pd.date_range('2024-01-01', periods=300, freq='D')[i]
        product = np.random.choice(products, p=[0.3, 0.25, 0.15, 0.2, 0.1])  # Dark chocolate most popular
        region = np.random.choice(regions)
        
        # Seasonal effects
        month = date.month
        seasonal_multiplier = 1.0
        if month in [11, 12]:  # Holiday season
            seasonal_multiplier = 1.5
        elif month in [6, 7, 8]:  # Summer (lower for chocolate)
            seasonal_multiplier = 0.7
        
        # Product-specific base sales
        base_sales = {'Dark Chocolate': 200, 'Milk Chocolate': 180, 'White Chocolate': 120, 
                     'Truffle': 150, 'Caramel Chocolate': 100}[product]
        
        sales = int(base_sales * seasonal_multiplier * np.random.uniform(0.7, 1.3))
        revenue = sales * np.random.uniform(12, 18)  # Price per unit varies
        
        data.append({
            'Date': date,
            'Product': product,
            'Region': region,
            'Sales': sales,
            'Revenue': revenue,
            'Month': months[month-1]
        })
    
    return pd.DataFrame(data)

def analyze_best_sellers(df, metric='Sales'):
    """Analyze best sellers based on selected metric"""
    
    # Product analysis
    product_analysis = df.groupby('Product').agg({
        'Sales': 'sum',
        'Revenue': 'sum',
        'Date': 'count'
    }).rename(columns={'Date': 'Transactions'}).round(2)
    
    # Regional analysis
    regional_analysis = df.groupby('Region').agg({
        'Sales': 'sum',
        'Revenue': 'sum',
        'Date': 'count'
    }).rename(columns={'Date': 'Transactions'}).round(2)
    
    # Monthly analysis
    monthly_analysis = df.groupby('Month').agg({
        'Sales': 'sum',
        'Revenue': 'sum',
        'Date': 'count'
    }).rename(columns={'Date': 'Transactions'}).round(2)
    
    # Time series analysis
    daily_analysis = df.groupby('Date').agg({
        'Sales': 'sum',
        'Revenue': 'sum'
    }).round(2)
    
    # Best performers
    best_product = product_analysis[metric].idxmax()
    best_region = regional_analysis[metric].idxmax()
    best_month = monthly_analysis[metric].idxmax()
    
    # Worst performers
    worst_product = product_analysis[metric].idxmin()
    worst_region = regional_analysis[metric].idxmin()
    worst_month = monthly_analysis[metric].idxmin()
    
    return {
        'product_analysis': product_analysis.sort_values(metric, ascending=False),
        'regional_analysis': regional_analysis.sort_values(metric, ascending=False),
        'monthly_analysis': monthly_analysis.sort_values(metric, ascending=False),
        'daily_analysis': daily_analysis,
        'best_performers': {
            'product': best_product,
            'region': best_region,
            'month': best_month
        },
        'worst_performers': {
            'product': worst_product,
            'region': worst_region,
            'month': worst_month
        }
    }

def create_best_seller_charts(df, analysis, metric='Sales'):
    """Create comprehensive best seller visualizations"""
    
    # 1. Top Products Bar Chart
    fig_products = px.bar(
        x=analysis['product_analysis'].index,
        y=analysis['product_analysis'][metric],
        title=f"🏆 Best Selling Products by {metric}",
        labels={'x': 'Products', 'y': metric},
        color=analysis['product_analysis'][metric],
        color_continuous_scale='viridis'
    )
    fig_products.update_layout(showlegend=False, height=400)
    
    # 2. Regional Performance Pie Chart
    fig_regions = px.pie(
        values=analysis['regional_analysis'][metric],
        names=analysis['regional_analysis'].index,
        title=f"🌍 Regional {metric} Distribution",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    fig_regions.update_layout(height=400)
    
    # 3. Monthly Trends Line Chart
    fig_monthly = px.line(
        x=analysis['monthly_analysis'].index,
        y=analysis['monthly_analysis'][metric],
        title=f"📅 Monthly {metric} Trends",
        markers=True
    )
    fig_monthly.update_layout(height=400)
    fig_monthly.update_traces(line=dict(width=3), marker=dict(size=8))
    
    # 4. Product vs Region Heatmap
    pivot_data = df.pivot_table(values=metric, index='Product', columns='Region', aggfunc='sum', fill_value=0)
    fig_heatmap = px.imshow(
        pivot_data,
        title=f"🔥 Product-Region {metric} Heatmap",
        color_continuous_scale='RdYlBu_r',
        aspect='auto'
    )
    fig_heatmap.update_layout(height=400)
    
    # 5. Time Series Analysis
    fig_timeseries = px.line(
        analysis['daily_analysis'],
        y=metric,
        title=f"📈 Daily {metric} Trend Over Time",
        labels={'Date': 'Date', metric: metric}
    )
    fig_timeseries.update_layout(height=400)
    
    # 6. Top vs Bottom Performers Comparison
    top_3_products = analysis['product_analysis'].head(3)
    bottom_3_products = analysis['product_analysis'].tail(3)
    
    fig_comparison = make_subplots(
        rows=1, cols=2,
        subplot_titles=("🏆 Top 3 Performers", "📉 Bottom 3 Performers"),
        specs=[[{"type": "bar"}, {"type": "bar"}]]
    )
    
    fig_comparison.add_trace(
        go.Bar(x=top_3_products.index, y=top_3_products[metric], 
               marker_color='green', name="Top Performers"),
        row=1, col=1
    )
    
    fig_comparison.add_trace(
        go.Bar(x=bottom_3_products.index, y=bottom_3_products[metric], 
               marker_color='red', name="Bottom Performers"),
        row=1, col=2
    )
    
    fig_comparison.update_layout(height=400, showlegend=False)
    
    return {
        'products': fig_products,
        'regions': fig_regions,
        'monthly': fig_monthly,
        'heatmap': fig_heatmap,
        'timeseries': fig_timeseries,
        'comparison': fig_comparison
    }

def display_insights(analysis, metric='Sales'):
    """Display key business insights"""
    
    best = analysis['best_performers']
    worst = analysis['worst_performers']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="insight-box">
            <h4>🏆 Best Performers</h4>
            <p><strong>Product:</strong> {best['product']}</p>
            <p><strong>Region:</strong> {best['region']}</p>
            <p><strong>Month:</strong> {best['month']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="insight-box">
            <h4>📉 Needs Attention</h4>
            <p><strong>Product:</strong> {worst['product']}</p>
            <p><strong>Region:</strong> {worst['region']}</p>
            <p><strong>Month:</strong> {worst['month']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        total_sales = analysis['product_analysis']['Sales'].sum()
        total_revenue = analysis['product_analysis']['Revenue'].sum()
        avg_transaction = analysis['product_analysis']['Transactions'].mean()
        
        st.markdown(f"""
        <div class="insight-box">
            <h4>📊 Key Metrics</h4>
            <p><strong>Total Sales:</strong> {total_sales:,.0f}</p>
            <p><strong>Total Revenue:</strong> ${total_revenue:,.0f}</p>
            <p><strong>Avg Transactions:</strong> {avg_transaction:.0f}</p>
        </div>
        """, unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">🏆 Best Seller Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.header("📊 Dashboard Controls")
    
    # Data source selection
    data_source = st.sidebar.radio(
        "Choose Data Source:",
        ["📁 Upload CSV File", "🎯 Use Sample Data"]
    )
    
    df = None
    
    if data_source == "📁 Upload CSV File":
        uploaded_file = st.sidebar.file_uploader(
            "Choose a CSV file",
            type="csv",
            help="Upload your sales data CSV file"
        )
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.sidebar.success(f"✅ File uploaded successfully! ({len(df)} rows)")
            except Exception as e:
                st.sidebar.error(f"❌ Error reading file: {str(e)}")
    
    else:
        df = load_sample_data()
        st.sidebar.success("✅ Sample data loaded successfully!")
    
    if df is not None:
        # Data preview
        with st.expander("📋 Data Preview", expanded=False):
            st.dataframe(df.head(10))
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Rows", len(df))
            with col2:
                st.metric("Total Columns", len(df.columns))
            with col3:
                st.metric("Date Range", f"{df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}")
        
        # Analysis controls
        st.sidebar.subheader("🔧 Analysis Settings")
        
        # Metric selection
        available_metrics = [col for col in df.columns if df[col].dtype in ['int64', 'float64']]
        metric = st.sidebar.selectbox(
            "Select Metric for Analysis:",
            available_metrics,
            index=0 if 'Sales' in available_metrics else 0
        )
        
        # Date range filter
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
            date_range = st.sidebar.date_input(
                "Select Date Range:",
                value=(df['Date'].min(), df['Date'].max()),
                min_value=df['Date'].min(),
                max_value=df['Date'].max()
            )
            
            if len(date_range) == 2:
                df = df[(df['Date'] >= pd.to_datetime(date_range[0])) & 
                       (df['Date'] <= pd.to_datetime(date_range[1]))]
        
        # Product filter
        if 'Product' in df.columns:
            selected_products = st.sidebar.multiselect(
                "Filter by Products:",
                options=df['Product'].unique(),
                default=df['Product'].unique()
            )
            df = df[df['Product'].isin(selected_products)]
        
        # Region filter
        if 'Region' in df.columns:
            selected_regions = st.sidebar.multiselect(
                "Filter by Regions:",
                options=df['Region'].unique(),
                default=df['Region'].unique()
            )
            df = df[df['Region'].isin(selected_regions)]
        
        # Perform analysis
        if st.sidebar.button("🚀 Run Analysis", type="primary"):
            with st.spinner("Analyzing best sellers..."):
                analysis = analyze_best_sellers(df, metric)
                charts = create_best_seller_charts(df, analysis, metric)
                
                # Display insights
                st.subheader("💡 Key Insights")
                display_insights(analysis, metric)
                
                # Display charts
                st.subheader("📊 Best Seller Visualizations")
                
                # Row 1: Products and Regions
                col1, col2 = st.columns(2)
                with col1:
                    st.plotly_chart(charts['products'], use_container_width=True)
                with col2:
                    st.plotly_chart(charts['regions'], use_container_width=True)
                
                # Row 2: Monthly trends and Heatmap
                col1, col2 = st.columns(2)
                with col1:
                    st.plotly_chart(charts['monthly'], use_container_width=True)
                with col2:
                    st.plotly_chart(charts['heatmap'], use_container_width=True)
                
                # Row 3: Time series and Comparison
                col1, col2 = st.columns(2)
                with col1:
                    st.plotly_chart(charts['timeseries'], use_container_width=True)
                with col2:
                    st.plotly_chart(charts['comparison'], use_container_width=True)
                
                # Detailed Analysis Tables
                st.subheader("📈 Detailed Analysis")
                
                tab1, tab2, tab3 = st.tabs(["🏆 Product Rankings", "🌍 Regional Performance", "📅 Monthly Trends"])
                
                with tab1:
                    st.dataframe(analysis['product_analysis'], use_container_width=True)
                
                with tab2:
                    st.dataframe(analysis['regional_analysis'], use_container_width=True)
                
                with tab3:
                    st.dataframe(analysis['monthly_analysis'], use_container_width=True)
                
                # Export functionality
                st.subheader("💾 Export Results")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    # Export product analysis
                    csv_products = analysis['product_analysis'].to_csv()
                    st.download_button(
                        label="📊 Download Product Analysis",
                        data=csv_products,
                        file_name=f"product_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                
                with col2:
                    # Export regional analysis
                    csv_regions = analysis['regional_analysis'].to_csv()
                    st.download_button(
                        label="🌍 Download Regional Analysis",
                        data=csv_regions,
                        file_name=f"regional_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                
                with col3:
                    # Export monthly analysis
                    csv_monthly = analysis['monthly_analysis'].to_csv()
                    st.download_button(
                        label="📅 Download Monthly Analysis",
                        data=csv_monthly,
                        file_name=f"monthly_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
    
    else:
        st.info("👆 Please upload a CSV file or select sample data to begin analysis.")
        
        # Show expected data format
        st.subheader("📋 Expected Data Format")
        st.write("Your CSV file should contain columns like:")
        
        sample_format = pd.DataFrame({
            'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'Product': ['Dark Chocolate', 'Milk Chocolate', 'White Chocolate'],
            'Region': ['North', 'South', 'East'],
            'Sales': [150, 200, 120],
            'Revenue': [2250, 2800, 1680]
        })
        
        st.dataframe(sample_format)

if __name__ == "__main__":
    main()
