import pandas as pd
# import kagglehub
from kaggle.api.kaggle_api_extended import KaggleApi
import sqlite3
import os

# print("Downloading dataset from Kaggle...")
# path_to_data = kagglehub.dataset_download('patrickgendotti/mtg-all-cards')
# print(f"Dataset downloaded to: {path_to_data}")


api = KaggleApi()
api.authenticate()

dataset_name = 'patrickgendotti/mtg-all-cards'
download_path = './mtg_data'

print("Downloading dataset from Kaggle...")
api.dataset_download_files(dataset_name, path=download_path, unzip=True)