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
# Create SETS table
print("Creating SETS table")
conn.execute('''
    CREATE TABLE IF NOT EXISTS sets (
        set_code TEXT PRIMARY KEY,
        set_name TEXT,
        set_type TEXT,
        release_date TEXT
    )
''')
print("Creating SETS table")
set_df.to_sql('sets', conn, if_exists='append', index=False)

# Create CARDS table
print("Creating CARDS table")
conn.execute('''
    CREATE TABLE IF NOT EXISTS cards (
        card_id TEXT PRIMARY KEY,
        name TEXT,
        mana_cost TEXT,
        cmc REAL,
        type_line TEXT,
        oracle_text TEXT,
        power TEXT,
        toughness TEXT,
        colors TEXT,
        color_identity TEXT,
        rarity TEXT,
        set_code TEXT,
        image_url TEXT,
        FOREIGN KEY (set_code) REFERENCES sets(set_code)
    )
''')
cards_df.to_sql('cards', conn, if_exists='append', index=False)

# Create statement for deck table
print("Creating DECKS table")
conn.execute('''
    CREATE TABLE IF NOT EXISTS decks (
    deck_id INTEGER PRIMARY KEY AUTOINCREMENT,
    deck_name TEXT NOT NULL,
    format TEXT NOT NULL,
    description TEXT NOT NULL,
    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')
# Create statement for deck_cards table (join table).
# Needed to add ON DELETE CASCADE to foreign keys or the delete operations kept failing.
print("Creating DECK_CARDS table")
conn.execute('''
    CREATE TABLE IF NOT EXISTS deck_cards (
    deck_id INTEGER NOT NULL,
    card_id TEXT NOT NULL,
    quantity INTEGER DEFAULT 1,
    PRIMARY KEY (deck_id, card_id),
    FOREIGN KEY (deck_id) REFERENCES decks(deck_id) ON DELETE CASCADE,
    FOREIGN KEY (card_id) REFERENCES cards(card_id) ON DELETE CASCADE
    )
''')

# Create statement for collection table.
# Empty to begin with. No collections to start with.
print("Creating COLLECTION table")
conn.execute('''
    CREATE TABLE IF NOT EXISTS collections (
        collection_id INTEGER PRIMARY KEY AUTOINCREMENT,
        creator_name TEXT NOT NULL,
        date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# creating COLLECTION_CARDS table (join table).
# Same as above needed to add ON DELETE CASCADE to foreign keys or the delete operations kept failing.
print("Creating COLLECTION_CARDS table")
conn.execute('''
             CREATE TABLE IF NOT EXISTS collection_cards
             (
                 collection_id INTEGER NOT NULL,
                 card_id       TEXT    NOT NULL,
                 quantity      INTEGER DEFAULT 1,
                 PRIMARY KEY (collection_id, card_id),
                 FOREIGN KEY (collection_id) REFERENCES collections (collection_id) ON DELETE CASCADE,
                 FOREIGN KEY (card_id) REFERENCES cards (card_id) ON DELETE CASCADE
             )
             ''')

conn.commit()

print(f"\nDatabase created successfully at: {db_path}")
print(f"Total cards: {len(cards_df)}")
print(f"Total sets: {len(set_df)}")


print("Database tables:")
tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table'", conn)
print(tables)

conn.close()

print("\nDone.")