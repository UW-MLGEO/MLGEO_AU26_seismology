"""Clean the raw metadata into data/clean/ by running notebooks/data_cleaning.ipynb.

Run scripts/download_data.py first. Existing files in data/clean/ are overwritten.

Usage: pixi run python scripts/clean_data.py
"""
from run_notebook import run_notebook

if __name__ == "__main__":
    run_notebook("data_cleaning.ipynb")
