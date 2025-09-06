import pandas as pd
import matplotlib.pyplot as plt

def simple_csv_visualization():
    """Simple example of CSV data visualization"""
    
    print("📊 Simple CSV Data Visualization Example")
    print("="*50)
    
    # Load the CSV file
    try:
        df = pd.read_csv('sample_data.csv')
        print(f"✅ Loaded {len(df)} rows of data")
        print("\n📋 First 5 rows:")
        print(df.head())
        
        # Basic statistics
        print(f"\n📈 Basic Statistics:")
        print(df.describe())
        
        # Create a simple bar chart
        plt.figure(figsize=(10, 6))
        region_sales = df.groupby('Region')['Sales'].sum()
        plt.bar(region_sales.index, region_sales.values, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
        plt.title('Total Sales by Region', fontsize=16, fontweight='bold')
        plt.xlabel('Region', fontsize=12)
        plt.ylabel('Total Sales', fontsize=12)
        plt.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for i, v in enumerate(region_sales.values):
            plt.text(i, v + 10, str(v), ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.show()
        
        # Create a line chart for sales trend
        plt.figure(figsize=(12, 6))
        plt.plot(df.index, df['Sales'], marker='o', linewidth=2, markersize=6, color='#FF6B6B')
        plt.title('Sales Trend Over Time', fontsize=16, fontweight='bold')
        plt.xlabel('Day', fontsize=12)
        plt.ylabel('Sales', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
        
        # Create a pie chart for product distribution
        plt.figure(figsize=(8, 8))
        product_counts = df['Product'].value_counts()
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
        plt.pie(product_counts.values, labels=product_counts.index, autopct='%1.1f%%', 
                colors=colors, startangle=90, explode=(0.05, 0.05, 0.05))
        plt.title('Product Distribution', fontsize=16, fontweight='bold')
        plt.axis('equal')
        plt.tight_layout()
        plt.show()
        
        print("\n✅ Visualization complete!")
        
    except FileNotFoundError:
        print("❌ CSV file not found. Make sure 'sample_data.csv' exists in the same directory.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    simple_csv_visualization()
