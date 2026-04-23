#!/bin/bash

echo "=========================================="
echo " Stroke Detection App (medspaCy Version)"
echo " One-click Setup and Run"
echo "=========================================="
echo

# -----------------------------------------
# Ensure conda is available
# -----------------------------------------
if ! command -v conda &> /dev/null
then
    echo "ERROR: Conda not found."
    echo "Please install Miniconda and restart Terminal."
    exit 1
fi

# -----------------------------------------
# Initialize conda (required on macOS)
# -----------------------------------------
source "$(conda info --base)/etc/profile.d/conda.sh"

# -----------------------------------------
# Create environment if missing
# -----------------------------------------
if ! conda info --envs | grep -q "^stroke_app"
then
    echo "Creating conda environment 'stroke_app'..."
    conda create -n stroke_app python=3.10 -y
fi

# -----------------------------------------
# Activate environment
# -----------------------------------------
conda activate stroke_app

# -----------------------------------------
# Upgrade pip
# -----------------------------------------
python -m pip install --upgrade pip

# -----------------------------------------
# Install dependencies
# -----------------------------------------
echo "Installing dependencies..."
pip install -r requirements.txt

# -----------------------------------------
# Install spaCy language model
# -----------------------------------------
python -m spacy download en_core_web_sm

# -----------------------------------------
# Sanity check
# -----------------------------------------
python - <<EOF
import medspacy, spacy
print("medspaCy OK:", medspacy.__version__)
print("spaCy OK:", spacy.__version__)
EOF

# -----------------------------------------
# Run Streamlit app
# -----------------------------------------
echo "Starting application..."
streamlit run app.py
