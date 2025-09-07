#!/usr/bin/env python3
"""
Best Seller Analytics Setup Script
This script helps set up the virtual environment and install dependencies
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully!")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during {description}:")
        print(f"Command: {command}")
        print(f"Error: {e.stderr}")
        return False

def main():
    print("🏆 Best Seller Analytics Setup")
    print("=" * 50)
    
    # Check if we're in the right directory
    current_dir = Path.cwd()
    if not (current_dir / "best_seller_app.py").exists():
        print("❌ Please run this script from the csv_data_visualization directory")
        print("   where best_seller_app.py is located")
        return
    
    # Check if virtual environment exists
    env_path = current_dir / "env"
    if not env_path.exists():
        print("📁 Virtual environment not found. Creating one...")
        if not run_command("python -m venv env", "Creating virtual environment"):
            return
    else:
        print("✅ Virtual environment already exists")
    
    # Determine activation script based on OS
    if os.name == 'nt':  # Windows
        activate_script = env_path / "Scripts" / "activate.bat"
        pip_path = env_path / "Scripts" / "pip.exe"
        python_path = env_path / "Scripts" / "python.exe"
    else:  # Unix/Linux/Mac
        activate_script = env_path / "bin" / "activate"
        pip_path = env_path / "bin" / "pip"
        python_path = env_path / "bin" / "python"
    
    # Install dependencies
    if (current_dir / "requirements_bestseller.txt").exists():
        install_cmd = f'"{pip_path}" install -r requirements_bestseller.txt'
        if not run_command(install_cmd, "Installing dependencies"):
            return
    else:
        print("❌ requirements_bestseller.txt not found")
        return
    
    # Create run script
    if os.name == 'nt':  # Windows
        run_script_content = f'''@echo off
echo 🏆 Starting Best Seller Analytics Dashboard...
call "{activate_script}"
streamlit run best_seller_app.py
pause
'''
        run_script_path = current_dir / "run_bestseller.bat"
    else:  # Unix/Linux/Mac
        run_script_content = f'''#!/bin/bash
echo "🏆 Starting Best Seller Analytics Dashboard..."
source "{activate_script}"
streamlit run best_seller_app.py
'''
        run_script_path = current_dir / "run_bestseller.sh"
    
    with open(run_script_path, 'w') as f:
        f.write(run_script_content)
    
    if os.name != 'nt':
        os.chmod(run_script_path, 0o755)
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next Steps:")
    print("1. To activate the virtual environment manually:")
    if os.name == 'nt':
        print(f"   {activate_script}")
    else:
        print(f"   source {activate_script}")
    
    print("\n2. To run the Best Seller Analytics Dashboard:")
    if os.name == 'nt':
        print("   Double-click run_bestseller.bat")
        print("   OR run: run_bestseller.bat")
    else:
        print("   ./run_bestseller.sh")
    
    print("\n3. Or run manually:")
    print("   streamlit run best_seller_app.py")
    
    print("\n🌐 The dashboard will open in your web browser at:")
    print("   http://localhost:8501")
    
    print("\n📊 Features included:")
    print("   • CSV file upload and analysis")
    print("   • Best seller identification")
    print("   • Interactive charts and visualizations")
    print("   • Regional and temporal analysis")
    print("   • Export functionality")
    print("   • Sample data for testing")

if __name__ == "__main__":
    main()
