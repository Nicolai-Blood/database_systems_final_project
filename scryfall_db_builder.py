import pandas as pd
import requests
import sqlite3

print("Getting MTG card data from scryfall")

response = requests.get('https://api.scryfall.com/bulk-data')
data_json = response.json()

# Find cards with images
default_cards = None
for item in data_json['data']:
    if item['type'] == 'default_cards':
        default_cards = item
        break

download_url = default_cards['download_uri']
print(f"Downloading card data from: {download_url}")
print("This may take a minute.")

cards_response = requests.get(download_url)
all_cards = cards_response.json()
print(f"Found {len(all_cards)} cards")

print("Parsing card data")

# get card info ready to be inserted into tables
card_data = []
# Dict to store sets. Must be unique
set_data = {}

for card in all_cards:
    if 'image_uris' not in card:
        continue

    card_info = {
         'card_id': card['id'],
        'name': card['name'],
        'mana_cost': card.get('mana_cost', ''),
        'cmc': card.get('cmc', 0),
        'type_line': card['type_line'],
        'oracle_text': card.get('oracle_text', ''),
        'power': card.get('power'),
        'toughness': card.get('toughness'),
        'colors': ','.join(card.get('colors', [])),
        'color_identity': ','.join(card.get('color_identity', [])),
        'rarity': card['rarity'],
        'set_code': card['set'],
        'image_url': card['image_uris']['normal']
    }

    card_data.append(card_info)

    # get together set data
    set_code = card['set']
    if set_code not in set_data:
        set_data[set_code] = {
            'set_code': set_code,
            'set_name': card['set_name'],
            'set_type': card['set_type'],
            'release_date': card['released_at']
        }

print(f"Got {len(card_data)} cards with images (hopefully) and {len(set_data)} unique sets.")



cards_df = pd.DataFrame(card_data)
set_df = pd.DataFrame(list(set_data.values()))

print("Moving data to tables in SQLite database")

db_path = "./mtg_cards.db"

conn = sqlite3.connect(db_path)

# conn.execute('''PRAGMA foreign_keys = ON''')
print("Creating SETS table")
set_df.to_sql('SETS', conn, if_exists='replace', index=False)

print("Creating CARDS table")
cards_df.to_sql('CARDS', conn, if_exists='replace', index=False)

print("Creating CARDS table")
conn.execute()



conn.close()

print("\nDone.")