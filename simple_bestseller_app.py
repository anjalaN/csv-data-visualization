import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

# Page configuration
st.set_page_config(
    page_title="🍫 Chocolate Sales Dashboard", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #8B4513;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #8B4513 0%, #D2691E 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .insight-box {
        background: #FFF8DC;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #8B4513;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">🍫 Chocolate Sales Analytics Dashboard</h1>', unsafe_allow_html=True)

# Sidebar
st.sidebar.header("📊 Dashboard Controls")

# Sample data
def create_sample_data():
    import numpy as np
    np.random.seed(42)
    
    products = ['Dark Chocolate', 'Milk Chocolate', 'White Chocolate', 'Truffle', 'Caramel Chocolate']
    regions = ['North', 'South', 'East', 'West', 'Central']
    
    data = []
    for i in range(200):
        date = pd.date_range('2024-01-01', periods=200, freq='D')[i]
        product = np.random.choice(products, p=[0.3, 0.25, 0.15, 0.2, 0.1])
        region = np.random.choice(regions)
        
        # Seasonal effects
        month = date.month
        seasonal_multiplier = 1.0
        if month in [11, 12]:  # Holiday season
            seasonal_multiplier = 1.5
        elif month in [6, 7, 8]:  # Summer
            seasonal_multiplier = 0.7
        
        base_sales = {'Dark Chocolate': 200, 'Milk Chocolate': 180, 'White Chocolate': 120, 
                     'Truffle': 150, 'Caramel Chocolate': 100}[product]
        
        sales = int(base_sales * seasonal_multiplier * np.random.uniform(0.7, 1.3))
        revenue = sales * np.random.uniform(12, 18)
        
        data.append({
            'Date': date,
            'Product': product,
            'Region': region,
            'Sales': sales,
            'Revenue': revenue
        })
    
    return pd.DataFrame(data)

# Data source selection
data_source = st.sidebar.radio(
    "Choose Data Source:",
    ["📁 Upload CSV File", "🎯 Use Sample Data"]
)

df = None

if data_source == "📁 Upload CSV File":
    uploaded_file = st.sidebar.file_uploader(
        "Upload your Chocolate Sales CSV", 
        type=["csv"],
        help="Upload your sales data CSV file"
    )
    
    if uploaded_file:
        try:
            df = pd.read_csv(uploaded_file)
            st.sidebar.success(f"✅ File uploaded successfully! ({len(df)} rows)")
        except Exception as e:
            st.sidebar.error(f"❌ Error reading file: {str(e)}")
else:
    df = create_sample_data()
    st.sidebar.success("✅ Sample data loaded successfully!")

if df is not None:
    # Data cleaning
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df = df.dropna(subset=['Date', 'Product', 'Region', 'Sales', 'Revenue'])
    
    # Analysis
    product_sales = df.groupby("Product")["Sales"].sum().sort_values(ascending=False)
    region_sales = df.groupby("Region")["Sales"].sum()
    monthly_sales = df.groupby(df["Date"].dt.to_period("M"))["Sales"].sum()
    product_revenue = df.groupby("Product")["Revenue"].sum().sort_values(ascending=False)
    monthly_revenue = df.groupby(df["Date"].dt.to_period("M"))["Revenue"].sum()
    
    # Key Insights
    st.subheader("💡 Key Business Insights")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>🏆 Best Product</h3>
            <h2>{product_sales.idxmax()}</h2>
            <p>{product_sales.max():,.0f} sales</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>🌍 Best Region</h3>
            <h2>{region_sales.idxmax()}</h2>
            <p>{region_sales.max():,.0f} sales</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>📈 Best Month</h3>
            <h2>{monthly_sales.idxmax()}</h2>
            <p>{monthly_sales.max():,.0f} sales</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>💰 Total Revenue</h3>
            <h2>${df['Revenue'].sum():,.0f}</h2>
            <p>{len(df)} transactions</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Additional insights
    st.markdown(f"""
    <div class="insight-box">
        <h4>📊 Performance Summary</h4>
        <p><strong>📉 Worst Product:</strong> {product_sales.idxmin()} ({product_sales.min():,.0f} sales)</p>
        <p><strong>📉 Worst Month:</strong> {monthly_sales.idxmin()} ({monthly_sales.min():,.0f} sales)</p>
        <p><strong>📊 Average Daily Sales:</strong> {df['Sales'].mean():.0f} units</p>
        <p><strong>💡 Top Product Market Share:</strong> {(product_sales.max() / product_sales.sum() * 100):.1f}%</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Charts
    st.subheader("📊 Best Seller Visualizations")
    
    # Row 1: Product and Region Analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏆 Sales by Product (Best Sellers)")
        fig, ax = plt.subplots(figsize=(10, 6))
        colors = ['#8B4513' if i == 0 else '#D2691E' if i == 1 else '#CD853F' for i in range(len(product_sales))]
        product_sales.plot(kind="bar", color=colors, ax=ax)
        ax.set_ylabel("Total Sales")
        ax.set_xlabel("Products")
        ax.set_title("Product Performance Ranking")
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.subheader("🌍 Sales Distribution by Region")
        fig, ax = plt.subplots(figsize=(8, 8))
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57']
        region_sales.plot(kind="pie", autopct="%1.1f%%", ax=ax, colors=colors[:len(region_sales)])
        ax.set_ylabel("")
        ax.set_title("Regional Market Share")
        st.pyplot(fig)
    
    # Row 2: Trends Analysis
    col3, col4 = st.columns(2)
    
    with col3:
        st.subheader("📅 Monthly Sales Trend")
        fig, ax = plt.subplots(figsize=(10, 6))
        monthly_sales.plot(kind="line", marker="o", color="#8B4513", linewidth=3, markersize=8, ax=ax)
        ax.set_ylabel("Total Sales")
        ax.set_xlabel("Month")
        ax.set_title("Sales Performance Over Time")
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col4:
        st.subheader("💰 Revenue by Product")
        fig, ax = plt.subplots(figsize=(10, 6))
        colors = ['#32CD32' if i == 0 else '#FF6347' if i == len(product_revenue)-1 else '#4169E1' 
                 for i in range(len(product_revenue))]
        product_revenue.plot(kind="bar", color=colors, ax=ax)
        ax.set_ylabel("Total Revenue ($)")
        ax.set_xlabel("Products")
        ax.set_title("Revenue Performance by Product")
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
    
    # Row 3: Advanced Analysis
    st.subheader("📈 Advanced Analytics")
    
    col5, col6 = st.columns(2)
    
    with col5:
        st.subheader("💹 Revenue Trend Over Time")
        fig, ax = plt.subplots(figsize=(10, 6))
        monthly_revenue.plot(kind="line", marker="s", color="#DC143C", linewidth=3, markersize=8, ax=ax)
        ax.set_ylabel("Total Revenue ($)")
        ax.set_xlabel("Month")
        ax.set_title("Monthly Revenue Performance")
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col6:
        st.subheader("🔥 Top vs Bottom Performers")
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Get top 3 and bottom 2
        top_products = product_sales.head(3)
        bottom_products = product_sales.tail(2)
        
        # Create comparison
        comparison_data = pd.concat([top_products, bottom_products])
        colors = ['#32CD32', '#32CD32', '#32CD32', '#FF6B6B', '#FF6B6B']
        
        comparison_data.plot(kind="bar", color=colors[:len(comparison_data)], ax=ax)
        ax.set_ylabel("Total Sales")
        ax.set_xlabel("Products")
        ax.set_title("Best vs Worst Performers")
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
    
    # Data Tables
    st.subheader("📋 Detailed Analysis Tables")
    
    tab1, tab2, tab3 = st.tabs(["🏆 Product Rankings", "🌍 Regional Performance", "📅 Monthly Trends"])
    
    with tab1:
        product_analysis = pd.DataFrame({
            'Product': product_sales.index,
            'Total Sales': product_sales.values,
            'Total Revenue': [product_revenue[p] for p in product_sales.index],
            'Avg Revenue per Sale': [product_revenue[p]/product_sales[p] for p in product_sales.index]
        }).round(2)
        st.dataframe(product_analysis, use_container_width=True)
    
    with tab2:
        region_analysis = pd.DataFrame({
            'Region': region_sales.index,
            'Total Sales': region_sales.values,
            'Market Share (%)': [(sales/region_sales.sum()*100) for sales in region_sales.values]
        }).round(2)
        st.dataframe(region_analysis, use_container_width=True)
    
    with tab3:
        monthly_analysis = pd.DataFrame({
            'Month': monthly_sales.index.astype(str),
            'Total Sales': monthly_sales.values,
            'Total Revenue': monthly_revenue.values,
            'Avg Revenue per Sale': [monthly_revenue[m]/monthly_sales[m] for m in monthly_sales.index]
        }).round(2)
        st.dataframe(monthly_analysis, use_container_width=True)
    
    # Data Preview
    st.subheader("📑 Raw Data Preview")
    st.dataframe(df.head(20), use_container_width=True)
    
    # Export functionality
    st.subheader("💾 Export Data")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        csv_products = product_analysis.to_csv(index=False)
        st.download_button(
            label="📊 Download Product Analysis",
            data=csv_products,
            file_name="product_analysis.csv",
            mime="text/csv"
        )
    
    with col2:
        csv_regions = region_analysis.to_csv(index=False)
        st.download_button(
            label="🌍 Download Regional Analysis",
            data=csv_regions,
            file_name="regional_analysis.csv",
            mime="text/csv"
        )
    
    with col3:
        csv_monthly = monthly_analysis.to_csv(index=False)
        st.download_button(
            label="📅 Download Monthly Analysis",
            data=csv_monthly,
            file_name="monthly_analysis.csv",
            mime="text/csv"
        )

else:
    st.info("👆 Please upload a CSV file or select sample data to begin analysis.")
    
    # Show expected format
    st.subheader("📋 Expected CSV Format")
    sample_format = pd.DataFrame({
        'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'Product': ['Dark Chocolate', 'Milk Chocolate', 'White Chocolate'],
        'Region': ['North', 'South', 'East'],
        'Sales': [150, 200, 120],
        'Revenue': [2250, 2800, 1680]
    })
    st.dataframe(sample_format)
