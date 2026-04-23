@echo off
echo ==========================================
echo  Stroke Detection App
echo  One-click Setup and Run
echo ==========================================
echo.

REM -----------------------------------------
REM Ensure conda is available
REM -----------------------------------------
where conda >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Conda not found.
    echo Please open "Anaconda Prompt" and run this file again.
    pause
    exit /b 1
)

REM -----------------------------------------
REM Create environment if missing
REM -----------------------------------------
conda info --envs | findstr /C:"stroke_app" >nul
if %ERRORLEVEL% NEQ 0 (
    echo Creating conda environment "stroke_app"...
    conda create -n stroke_app python=3.10 -y
)

REM -----------------------------------------
REM Activate environment
REM -----------------------------------------
call conda activate stroke_app

REM -----------------------------------------
REM Upgrade pip
REM -----------------------------------------
python -m pip install --upgrade pip

REM -----------------------------------------
REM Install dependencies
REM -----------------------------------------
echo Installing dependencies...
pip install -r requirements.txt

REM -----------------------------------------
REM Install spaCy language model
REM -----------------------------------------
python -m spacy download en_core_web_sm

REM -----------------------------------------
REM Sanity check
REM -----------------------------------------
python -c "import medspacy, spacy; print('medspaCy OK:', medspacy.__version__); print('spaCy OK:', spacy.__version__)"

REM -----------------------------------------
REM Run Streamlit app
REM -----------------------------------------
echo Starting application...
streamlit run macce_app.py

pause
