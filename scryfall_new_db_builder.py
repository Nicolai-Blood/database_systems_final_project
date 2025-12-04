import pandas as pd
import requests
import sqlite3

print("Getting MTG card data from scryfall")

response = requests.get('https://api.scryfall.com/bulk-data')
data_json = response.json()

defaul