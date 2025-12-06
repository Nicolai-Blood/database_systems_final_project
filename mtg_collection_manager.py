import sqlite3
import pandas as pd
import datetime as dt

DB_PATH = './mtg_cards.db'


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def card_search():
    """Allows searching for cards by type, color and name, of course."""
    print("\n Searching for cards")
    print("1. Search by name")
    print("2. Search by color")
    print("3. Search by type")
    # print("4. Browse all cards in pages?")

    search_input = input("Choose how you would like to search cards: ")

    conn = get_db_connection()

    if search_input == "1":
        name = input("Enter card name (does not have to be exact): ").strip()
        query = f"SELECT card_id, name, mana_cost, type_line, colors FROM cards WHERE name LIKE '%{name}%' limit 20"
        search_result_df = pd.read_sql(query, conn)
    elif search_input == "2":
        # TODO: Add input validation. Only allow white, blue, black, red, green.
        color = input("Enter card color (white, blue, black, red, green): ").strip()
        query = f"SELECT card_id, name, mana_cost, type_line, colors FROM cards WHERE colors LIKE '%{color}%' limit 20"
        search_result_df = pd.read_sql(query, conn)
    elif search_input == '3':
        card_type = input("Enter card type (creature, land, artifact, planeswalker, etc): ").strip()
        query = f"SELECT card_id, name, mana_cost, type_line, colors FROM cards WHERE type_line LIKE '%{card_type}%' limit 20"
        search_result_df = pd.read_sql(query, conn)
    elif search_input == '4':
        query = "SELECT card_id, name, mana_cost, type_line, colors FROM cards limit 50"
        search_result_df = pd.read_sql(query, conn)
    else:
        print("Invalid input. Enter a valid option:")
        conn.close()
        return

    if search_result_df.empty:
        print("No cards found!")
    else:
        print(f"\nFound {len(search_result_df)} cards:")
        print(search_result_df.to_string(index=False))
    conn.close()


def view_decks():
    print("Viewing all decks")
    conn = get_db_connection()

    query = """
            SELECT decks.deck_id, decks.deck_name, decks.format, decks.description, count(deck_cards.card_id)
            FROM decks
                     LEFT JOIN deck_cards ON decks.deck_id = deck_cards.deck_id
            GROUP BY decks.deck_id;
            """

    decks_df = pd.read_sql(query, conn)

    if decks_df.empty:
        print("No decks found! Create a deck first to view it here.")
    else:
        print(decks_df.to_string(index=False))

    conn.close()


def view_contents_of_deck():
    print("Viewing contents of deck")

    deck_to_view_id = input("Enter deck ID: ").strip()

    conn = get_db_connection()

    # get info for deck
    deck_info = pd.read_sql("SELECT * FROM decks WHERE deck_id = ?", conn, params=(deck_to_view_id,))
    if deck_info.empty:
        print("Deck not found!")
        conn.close()
        return

    print(f"\nDeck: {deck_info['deck_name'].values[0]}")
    print(f"Format: {deck_info['format'].values[0]}")
    print(f"Description: {deck_info['description'].values[0]}")

    query = """
            SELECT cards.name, cards.mana_cost, cards.type_line, deck_cards.quantity
            FROM deck_cards
                     JOIN cards ON deck_cards.card_id = cards.card_id
            WHERE deck_cards.deck_id = ?
            ORDER BY CARDS.cmc, CARDS.name DESC; 

            """

    cards_df = pd.read_sql(query, conn, params=(deck_to_view_id,))

    if cards_df.empty:
        print("\nThis deck is currently empty.")
    else:
        print(f"\nCards ({len(cards_df)} unique):")
        print(cards_df.to_string(index=False))
        print(f"\nTotal cards in deck: {cards_df['quantity'].sum()}")

    conn.close()


def view_collections():
    print("Viewing all collections")

    conn = get_db_connection()

    query = """
    SELECT COLLECTIONS.collection_id, COLLECTIONS.creator_name, COLLECTIONS.date_created, 
    COUNT(COLLECTION_CARDS.card_id) AS unique_cards_in_collection, SUM(COLLECTION_CARDS.quantity) AS total_cards_in_collection 
    FROM collections LEFT JOIN collection_cards ON collections.collection_id = collection_cards.collection_id GROUP BY collections.collection_id;
            """
    collections_df = pd.read_sql(query, conn)

    if collections_df.empty:
        print("No collections found! Go ahead and create one.")
    else:
        print(collections_df.to_string(index=False))
    conn.close()


def view_contents_of_collection():
    """View cards of a specific collection."""
    print("Viewing contents of collection")

    collection_id = input("Enter collection ID of the collection you want to view: ").strip()

    conn = get_db_connection()

    collection_info = pd.read_sql("SELECT * FROM collections WHERE collection_id = ?", conn, params=(collection_id,))

    if collection_info.empty:
        print("Collection not found!")
        conn.close()
        return

    print(f"\nCollection: {collection_info['creator_name'].values[0]}'s Collection")

    query = """
    SELECT cards.name, cards.set_code, cards.rarity, collection_cards.quantity 
    FROM collection_cards 
    JOIN CARDS on collection_cards.card_id = cards.card_id 
    WHERE collection_cards.collection_id = ? ORDER BY cards.name DESC 
    """

    cards_df = pd.read_sql(query, conn, params=(collection_id,))

    if cards_df.empty:
        print("\nThis collection is currently empty. Add cards to it first.")
    else:
        print(f"\nCards ({len(cards_df)} unique):")
        print(cards_df.to_string(index=False))
        print(f"\nTotal cards in collection: {cards_df['quantity'].sum()}")

    conn.close()

