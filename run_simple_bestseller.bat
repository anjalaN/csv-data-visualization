@echo off
echo 🏆 Starting Simple Best Seller Analytics Dashboard...
echo.
echo 📊 Loading Streamlit application...
echo 🌐 Dashboard will open at: http://localhost:8501
echo.
echo ✨ Features included:
echo    • CSV file upload and analysis
echo    • Best seller identification
echo    • Interactive charts and visualizations
echo    • Regional and temporal analysis
echo    • Export functionality
echo    • Built-in sample data
echo.
call env\Scripts\activate.bat
streamlit run simple_bestseller_app.py
pause
