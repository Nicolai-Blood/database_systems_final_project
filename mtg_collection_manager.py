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
            SELECT deck_id, deck_name, format, description, count(deck_cards.card_id)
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


