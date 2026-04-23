# Stroke Detection Demo

## What this app does
- Detects stroke mentions using medspaCy
- Applies negation detection
- Uses entity-driven clinical rules

## How to run

### 1. Download and unzip the app


-   Download the ZIP of this project
-   Unzip it to a folder (example):

```{=html}
<!-- -->
```
    C:\Users\<your_username>\stroke_detection_app


### 2. Install Miniconda (via Command Prompt)

#### Windows

``` bat
curl -o miniconda.exe https://repo.anaconda.com/miniconda/Miniconda3-latest-Windows-x86_64.exe
miniconda.exe /InstallationType=JustMe /RegisterPython=1 /S /D=%USERPROFILE%\Miniconda3
```

Restart Command Prompt and open **Miniconda Prompt**.

#### macOS

- Download Miniconda from:
  https://docs.conda.io/en/latest/miniconda.html
- Choose the installer matching your Mac (Apple Silicon or Intel)
- Install using the `.pkg` file
- Restart **Terminal**

Verify installation:
conda --version



### 3. Run the app

#### Windows 

-   Type cd C:\Users\<your_username>\stroke_detection_app
-   Type run

#### macOS

cd /Users/<your_username>/stroke_detection_app  
chmod +x run_app.sh  
./run_app.sh


## Notes
- Fully offline after setup
- Raw text saved only if user opts in
- For research use only

