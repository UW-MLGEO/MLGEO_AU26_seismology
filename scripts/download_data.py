"""Download the raw PNSN dataset into data/raw/ by running notebooks/Download_Data.ipynb.

Files that already exist are not downloaded again. The waveform file is about 6.3 GB.

Usage: pixi run python scripts/download_data.py
"""
from run_notebook import run_notebook

if __name__ == "__main__":
    run_notebook("Download_Data.ipynb")
