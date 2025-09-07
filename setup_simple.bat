@echo off
echo 🏆 Simple Best Seller Analytics Setup
echo ====================================
echo.

echo 📁 Activating virtual environment...
call env\Scripts\activate.bat

echo.
echo 📦 Installing simplified dependencies...
pip install --upgrade pip
pip install -r requirements_simple.txt

echo.
echo 🎉 Setup completed successfully!
echo.
echo 🚀 To run the Best Seller Analytics Dashboard:
echo    streamlit run simple_bestseller_app.py
echo.
echo 🌐 The dashboard will open at: http://localhost:8501
echo.
pause
