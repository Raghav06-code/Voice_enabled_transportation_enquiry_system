@echo off
echo Installing/Updating dependencies...
pip install -r requirements.txt
echo.
echo Launching Voice Based Transport Enquiry System...
python -m streamlit run streamlit_chatbot.py
pause
