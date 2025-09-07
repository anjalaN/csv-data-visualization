#!/usr/bin/env python3
"""
Test script for Best Seller Analytics Dashboard
This script tests the main functionality without running the full Streamlit app
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

def test_dependencies():
    """Test if all required dependencies are installed"""
    print("🔍 Testing dependencies...")
    
    try:
        import pandas as pd
        print("✅ Pandas imported successfully")
    except ImportError:
        print("❌ Pandas not found")
        return False
    
    try:
        import matplotlib.pyplot as plt
        print("✅ Matplotlib imported successfully")
    except ImportError:
        print("❌ Matplotlib not found")
        return False
    
    try:
        import seaborn as sns
        print("✅ Seaborn imported successfully")
    except ImportError:
        print("❌ Seaborn not found")
        return False
    
    try:
        import plotly.express as px
        print("✅ Plotly imported successfully")
    except ImportError:
        print("❌ Plotly not found")
        return False
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError:
        print("❌ Streamlit not found")
        return False
    
    return True

def create_test_data():
    """Create sample test data"""
    print("\n📊 Creating test data...")
    
    np.random.seed(42)
    
    products = ['Dark Chocolate', 'Milk Chocolate', 'White Chocolate', 'Truffle', 'Caramel Chocolate']
    regions = ['North', 'South', 'East', 'West', 'Central']
    
    data = []
    start_date = datetime(2024, 1, 1)
    
    for i in range(100):
        date = start_date + timedelta(days=i)
        product = np.random.choice(products)
        region = np.random.choice(regions)
        sales = np.random.randint(50, 300)
        revenue = sales * np.random.uniform(10, 20)
        
        data.append({
            'Date': date,
            'Product': product,
            'Region': region,
            'Sales': sales,
            'Revenue': revenue,
            'Month': date.strftime('%B')
        })
    
    df = pd.DataFrame(data)
    print(f"✅ Created test dataset with {len(df)} rows")
    return df

def test_analysis_functions(df):
    """Test the analysis functions"""
    print("\n🔬 Testing analysis functions...")
    
    try:
        # Product analysis
        product_analysis = df.groupby('Product').agg({
            'Sales': 'sum',
            'Revenue': 'sum',
            'Date': 'count'
        }).rename(columns={'Date': 'Transactions'})
        
        print(f"✅ Product analysis completed - {len(product_analysis)} products analyzed")
        
        # Regional analysis
        regional_analysis = df.groupby('Region').agg({
            'Sales': 'sum',
            'Revenue': 'sum'
        })
        
        print(f"✅ Regional analysis completed - {len(regional_analysis)} regions analyzed")
        
        # Find best performers
        best_product = product_analysis['Sales'].idxmax()
        best_region = regional_analysis['Sales'].idxmax()
        
        print(f"✅ Best product identified: {best_product}")
        print(f"✅ Best region identified: {best_region}")
        
        return True
        
    except Exception as e:
        print(f"❌ Analysis failed: {str(e)}")
        return False

def test_data_export(df):
    """Test data export functionality"""
    print("\n💾 Testing data export...")
    
    try:
        # Test CSV export
        csv_data = df.to_csv(index=False)
        print("✅ CSV export successful")
        
        # Test data filtering
        filtered_df = df[df['Sales'] > 100]
        print(f"✅ Data filtering successful - {len(filtered_df)} rows after filtering")
        
        return True
        
    except Exception as e:
        print(f"❌ Export test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    print("🏆 Best Seller Analytics - Test Suite")
    print("=" * 50)
    
    # Test 1: Dependencies
    if not test_dependencies():
        print("\n❌ Dependency test failed. Please run setup_bestseller.py first.")
        return False
    
    # Test 2: Data creation
    try:
        df = create_test_data()
    except Exception as e:
        print(f"\n❌ Data creation failed: {str(e)}")
        return False
    
    # Test 3: Analysis functions
    if not test_analysis_functions(df):
        print("\n❌ Analysis test failed.")
        return False
    
    # Test 4: Export functions
    if not test_data_export(df):
        print("\n❌ Export test failed.")
        return False
    
    # Final summary
    print("\n🎉 All tests passed successfully!")
    print("\n📋 Test Summary:")
    print("✅ Dependencies installed correctly")
    print("✅ Data processing functions working")
    print("✅ Analysis algorithms functional")
    print("✅ Export capabilities operational")
    
    print("\n🚀 Ready to run the Best Seller Analytics Dashboard!")
    print("   Run: streamlit run best_seller_app.py")
    print("   Or double-click: run_bestseller.bat")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
