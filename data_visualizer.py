import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class CSVDataVisualizer:
    def __init__(self, csv_file_path):
        """Initialize the visualizer with a CSV file"""
        self.csv_file_path = csv_file_path
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load CSV data into a pandas DataFrame"""
        try:
            self.df = pd.read_csv(self.csv_file_path)
            print(f"✅ Successfully loaded {len(self.df)} rows of data")
            print(f"📊 Columns: {list(self.df.columns)}")
            print(f"📈 Data types:\n{self.df.dtypes}")
            print(f"\n🔍 First 5 rows:")
            print(self.df.head())
        except Exception as e:
            print(f"❌ Error loading CSV file: {e}")
    
    def basic_info(self):
        """Display basic information about the dataset"""
        if self.df is None:
            print("❌ No data loaded")
            return
        
        print("\n" + "="*50)
        print("📊 DATASET OVERVIEW")
        print("="*50)
        print(f"Shape: {self.df.shape}")
        print(f"Memory usage: {self.df.memory_usage().sum()} bytes")
        print(f"\n📈 Statistical Summary:")
        print(self.df.describe())
        print(f"\n🔍 Missing values:")
        print(self.df.isnull().sum())
    
    def create_line_chart(self, x_col, y_col, title="Line Chart"):
        """Create a line chart"""
        plt.figure(figsize=(12, 6))
        plt.plot(self.df[x_col], self.df[y_col], marker='o', linewidth=2, markersize=6)
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel(x_col, fontsize=12)
        plt.ylabel(y_col, fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def create_bar_chart(self, x_col, y_col, title="Bar Chart"):
        """Create a bar chart"""
        plt.figure(figsize=(12, 6))
        bars = plt.bar(self.df[x_col], self.df[y_col], color='skyblue', edgecolor='navy', alpha=0.7)
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel(x_col, fontsize=12)
        plt.ylabel(y_col, fontsize=12)
        plt.xticks(rotation=45)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.0f}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.show()
    
    def create_histogram(self, column, bins=20, title="Histogram"):
        """Create a histogram"""
        plt.figure(figsize=(10, 6))
        plt.hist(self.df[column], bins=bins, color='lightgreen', edgecolor='black', alpha=0.7)
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel(column, fontsize=12)
        plt.ylabel('Frequency', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def create_scatter_plot(self, x_col, y_col, color_col=None, title="Scatter Plot"):
        """Create a scatter plot"""
        plt.figure(figsize=(10, 8))
        if color_col:
            scatter = plt.scatter(self.df[x_col], self.df[y_col], 
                                c=pd.Categorical(self.df[color_col]).codes, 
                                cmap='viridis', alpha=0.7, s=100)
            plt.colorbar(scatter, label=color_col)
        else:
            plt.scatter(self.df[x_col], self.df[y_col], alpha=0.7, s=100)
        
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel(x_col, fontsize=12)
        plt.ylabel(y_col, fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def create_pie_chart(self, column, title="Pie Chart"):
        """Create a pie chart"""
        plt.figure(figsize=(10, 8))
        value_counts = self.df[column].value_counts()
        colors = plt.cm.Set3(np.linspace(0, 1, len(value_counts)))
        
        wedges, texts, autotexts = plt.pie(value_counts.values, 
                                          labels=value_counts.index,
                                          autopct='%1.1f%%',
                                          colors=colors,
                                          startangle=90)
        
        plt.title(title, fontsize=16, fontweight='bold')
        plt.axis('equal')
        plt.tight_layout()
        plt.show()
    
    def create_heatmap(self, title="Correlation Heatmap"):
        """Create a correlation heatmap for numeric columns"""
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) < 2:
            print("❌ Need at least 2 numeric columns for correlation heatmap")
            return
        
        plt.figure(figsize=(10, 8))
        correlation_matrix = self.df[numeric_cols].corr()
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0,
                   square=True, linewidths=0.5)
        plt.title(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.show()
    
    def create_box_plot(self, column, group_by=None, title="Box Plot"):
        """Create a box plot"""
        plt.figure(figsize=(12, 6))
        if group_by:
            self.df.boxplot(column=column, by=group_by, figsize=(12, 6))
            plt.suptitle(title, fontsize=16, fontweight='bold')
        else:
            plt.boxplot(self.df[column])
            plt.title(title, fontsize=16, fontweight='bold')
            plt.ylabel(column, fontsize=12)
        
        plt.tight_layout()
        plt.show()
    
    def create_multiple_charts(self):
        """Create multiple visualization charts"""
        # Set up the plotting style
        plt.style.use('seaborn-v0_8')
        
        # Create a comprehensive dashboard
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('📊 CSV Data Visualization Dashboard', fontsize=20, fontweight='bold')
        
        # Chart 1: Sales by Region (Bar Chart)
        if 'Region' in self.df.columns and 'Sales' in self.df.columns:
            region_sales = self.df.groupby('Region')['Sales'].sum()
            axes[0, 0].bar(region_sales.index, region_sales.values, color='lightblue')
            axes[0, 0].set_title('Sales by Region', fontweight='bold')
            axes[0, 0].set_ylabel('Total Sales')
        
        # Chart 2: Revenue Distribution (Histogram)
        if 'Revenue' in self.df.columns:
            axes[0, 1].hist(self.df['Revenue'], bins=15, color='lightgreen', alpha=0.7)
            axes[0, 1].set_title('Revenue Distribution', fontweight='bold')
            axes[0, 1].set_xlabel('Revenue')
            axes[0, 1].set_ylabel('Frequency')
        
        # Chart 3: Sales vs Revenue (Scatter Plot)
        if 'Sales' in self.df.columns and 'Revenue' in self.df.columns:
            axes[1, 0].scatter(self.df['Sales'], self.df['Revenue'], alpha=0.7)
            axes[1, 0].set_title('Sales vs Revenue', fontweight='bold')
            axes[1, 0].set_xlabel('Sales')
            axes[1, 0].set_ylabel('Revenue')
        
        # Chart 4: Product Distribution (Pie Chart)
        if 'Product' in self.df.columns:
            product_counts = self.df['Product'].value_counts()
            axes[1, 1].pie(product_counts.values, labels=product_counts.index, autopct='%1.1f%%')
            axes[1, 1].set_title('Product Distribution', fontweight='bold')
        
        plt.tight_layout()
        plt.show()
    
    def export_charts(self, output_dir="charts"):
        """Export charts as image files"""
        import os
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        print(f"📁 Exporting charts to {output_dir}/ directory...")
        
        # Sales trend
        if 'Date' in self.df.columns and 'Sales' in self.df.columns:
            plt.figure(figsize=(12, 6))
            plt.plot(self.df['Date'], self.df['Sales'], marker='o')
            plt.title('Sales Trend Over Time')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(f'{output_dir}/sales_trend.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        print("✅ Charts exported successfully!")

def main():
    """Main function to demonstrate CSV data visualization"""
    print("🚀 CSV Data Visualization Tool")
    print("="*50)
    
    # Initialize the visualizer
    visualizer = CSVDataVisualizer('sample_data.csv')
    
    # Display basic information
    visualizer.basic_info()
    
    # Create various visualizations
    print("\n📊 Creating visualizations...")
    
    # Multiple charts dashboard
    visualizer.create_multiple_charts()
    
    # Individual charts
    if 'Sales' in visualizer.df.columns:
        visualizer.create_histogram('Sales', title='Sales Distribution')
    
    if 'Region' in visualizer.df.columns:
        visualizer.create_pie_chart('Region', title='Sales by Region')
    
    # Correlation heatmap
    visualizer.create_heatmap()
    
    # Export charts
    visualizer.export_charts()
    
    print("\n✅ Visualization complete!")
    print("💡 Tip: Modify the script to work with your own CSV files!")

if __name__ == "__main__":
    main()
