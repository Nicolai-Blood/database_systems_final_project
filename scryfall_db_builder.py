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
print("This may take a little while...")

cards_response = requests.get(download_url)
all_cards = cards_response.json()
print(f"Found {len(all_cards)} cards")

print("Parsing card data")

card_data = []

for card in all_cards:
    if 'image_uris' not in card:
        continue

    card_info = {
        'id': card['id'],
        'name': card['name'],
        'mana_cost': card.get('mana_cost', ''),
        'cmc': card.get('cmc', 0),  # converted mana cost
        'type_line': card['type_line'],
        'oracle_text': card.get('oracle_text', ''),
        'power': card.get('power'),
        'toughness': card.get('toughness'),
        'colors': ','.join(card.get('colors', [])),
        'color_identity': ','.join(card.get('color_identity', [])),
        'rarity': card['rarity'],
        'set_code': card['set'],
        'set_name': card['set_name'],
        'collector_number': card['collector_number'],
        'artist': card.get('artist', ''),
        'price_usd': card.get('prices', {}).get('usd'),
        'image_small': card['image_uris']['small'],
        'image_normal': card['image_uris']['normal'],
        'image_large': card['image_uris']['large'],
        'scryfall_uri': card['scryfall_uri']
    }

    card_data.append(card_info)

print(f"Got {len(card_data)} cards with images (hopefully)")


df = pd.DataFrame(card_data)

print("Moving data to SQLite database")

db_path = "./mtg_cards.db"

conn = sqlite3.connect(db_path)

df.to_sql('mtg_cards', conn, if_exists='replace', index=False)
conn.commit()

print(f"\nDatabase created successfully at: {db_path}")
print(f"Total cards in database: {len(df)}")

print("\nVerifying database contents...")
query_df = pd.read_sql("SELECT name, mana_cost, type_line, image_normal FROM mtg_cards LIMIT 5", conn)
print("\nSample cards:")
print(query_df)


conn.close()

print("\nDone.")