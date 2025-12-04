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
