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

print("Downloading dataset from Kaggle...\n")
api.dataset_download_files(dataset_name, path=download_path, unzip=True)



print("Loading data with pandas")

csv_files = [f for f in os.listdir(download_path) if f.endswith('.csv')]
csv_path = os.path.join(download_path, csv_files[0])

df = pd.read_csv(csv_path)

print(f"Loaded {len(df)} rows and {len(df.columns)} columns")

print(df.head())

