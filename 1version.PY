import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("🔧 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing packages: {e}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is too old. Please use Python 3.7+")
        return False

def run_example():
    """Run the simple example"""
    print("\n🚀 Running simple visualization example...")
    try:
        import pandas as pd
        import matplotlib.pyplot as plt
        
        # Load and display basic info about the data
        df = pd.read_csv('sample_data.csv')
        print(f"📊 Loaded dataset with {len(df)} rows and {len(df.columns)} columns")
        print(f"📋 Columns: {list(df.columns)}")
        
        # Quick visualization
        plt.figure(figsize=(10, 6))
        region_sales = df.groupby('Region')['Sales'].sum()
        bars = plt.bar(region_sales.index, region_sales.values, 
                      color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
        
        plt.title('Total Sales by Region', fontsize=16, fontweight='bold')
        plt.xlabel('Region', fontsize=12)
        plt.ylabel('Total Sales', fontsize=12)
        plt.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 10,
                    f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('quick_example.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✅ Example completed! Chart saved as 'quick_example.png'")
        return True
        
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        return False
    except Exception as e:
        print(f"❌ Error running example: {e}")
        return False

def main():
    """Main setup and run function"""
    print("🎯 CSV Data Visualization Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return
    
    # Install requirements
    if not install_requirements():
        print("⚠️  Package installation failed. You may need to install manually:")
        print("   pip install pandas matplotlib seaborn numpy")
        return
    
    # Run example
    if run_example():
        print("\n🎉 Setup complete! You can now:")
        print("   • Run 'python simple_example.py' for basic examples")
        print("   • Run 'python data_visualizer.py' for advanced features")
        print("   • Edit the CSV file to use your own data")
        print("   • Check README.md for detailed instructions")
    else:
        print("\n⚠️  Setup completed but example failed to run.")
        print("   Please check the error messages above.")

if __name__ == "__main__":
    main()
