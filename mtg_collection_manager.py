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
    print("4. Browse all cards in pages?")

    search_input = input("Choose how you would like to search cards: ")

    conn = get_db_connection()

    if search_input == "1":
        name = input("Enter card name (does not have to be exact): ").strip()
        query = f"SELECT card_id, name, mana_cost, type_line, colors FROM cards WHERE name LIKE '%{name}%' limit 20"
        search_result_df = pd.read_sql(query, conn)
    elif search_input == "2":
        # TODO: Add input validation. Only allow white, blue, black, red, green.
        color_map = {"white": "W", "blue": "U", "black": "B", "red": "R", "green": "G"}
        color_input = input("Enter card color (white, blue, black, red, green): ").strip()
        color = color_map[color_input]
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
    view_decks()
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
            ORDER BY CARDS.cmc, CARDS.name DESC; \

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
            SELECT COLLECTIONS.collection_id,
                   COLLECTIONS.creator_name,
                   COLLECTIONS.date_created,
                   COUNT(COLLECTION_CARDS.card_id) AS unique_cards_in_collection,
                   SUM(COLLECTION_CARDS.quantity)  AS total_cards_in_collection
            FROM collections
                     LEFT JOIN collection_cards ON collections.collection_id = collection_cards.collection_id
            GROUP BY collections.collection_id;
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
            WHERE collection_cards.collection_id = ?
            ORDER BY cards.name DESC \
            """

    cards_df = pd.read_sql(query, conn, params=(collection_id,))

    if cards_df.empty:
        print("\nThis collection is currently empty. Add cards to it first.")
    else:
        print(f"\nCards ({len(cards_df)} unique):")
        print(cards_df.to_string(index=False))
        print(f"\nTotal cards in collection: {cards_df['quantity'].sum()}")

    conn.close()


def create_deck():
    """Create a new deck."""

    print("Creating a new deck")
    deck_name = input("Enter deck name: ").strip()
    deck_format = input("Enter deck format (standard, modern, commander, etc.): ").strip()
    deck_description = input("Enter deck description: ").strip()

    conn = get_db_connection()
    curr = conn.cursor()

    curr.execute("INSERT INTO decks (deck_name, format, description) VALUES (?, ?, ?)",
                 (deck_name, deck_format, deck_description))
    deck_id = curr.lastrowid
    conn.commit()
    conn.close()

    print(f"Deck {deck_name} created successfully! Deck ID is: {deck_id}")


def add_cards_to_deck():
    """Add a single card to a deck."""
    print("Adding a card to a deck")

    # Show which decks are available
    view_decks()
    deck_to_add_id = input("Enter deck ID: ").strip()

    # Find the card to add
    card_name = input("Enter card name you would like to search for: ").strip()

    conn = get_db_connection()

    # Find cards with a similar name
    query = f"SELECT card_id, name, mana_cost, type_line FROM cards WHERE name LIKE '%{card_name}%' limit 20"
    search_result_df = pd.read_sql(query, conn)

    if search_result_df.empty:
        print("No cards found!")
        conn.close()
        return

    print("\nCard Search Results:")
    print(search_result_df.to_string(index=False))
    card_id_to_add = input("\nEnter card ID to add to deck: ").strip()
    quantity_to_add = input("Enter quantity of card to add to deck (default 1): ").strip() or "1"

    curr = conn.cursor()
    try:
        curr.execute("INSERT INTO deck_cards (deck_id, card_id, quantity) VALUES (?, ?, ?)",
                     (deck_to_add_id, card_id_to_add, quantity_to_add))
        conn.commit()
        print(f"\nAdded {quantity_to_add}x card(s) to deck")
    except sqlite3.Error as e:
        print(f"Error adding card to deck: {e}")

    conn.close()


def create_collection():
    print("\nCreating a new collection")

    name_of_creator = input("Enter your name: ").strip()

    conn = get_db_connection()
    curr = conn.cursor()

    curr.execute("INSERT INTO collections (creator_name, date_created) VALUES (?, ?)",
                 (name_of_creator, dt.datetime.now()))
    collection_id = curr.lastrowid
    conn.commit()
    conn.close()

    print(f"Collection created successfully! Collection ID is: {collection_id}")


def add_card_to_collection():
    print("\nAdding a card to a collection")

    view_collections()

    collection_id = input("\nEnter collection ID: ").strip()
    card_name = input("Enter card name you would like to search for: ").strip()

    conn = get_db_connection()

    query = f"SELECT card_id, name, set_code, rarity FROM cards WHERE name LIKE '%{card_name}%' limit 20"
    search_result_df = pd.read_sql(query, conn)

    if search_result_df.empty:
        print("No cards found!")
        conn.close()
        return

    print("\nCard Search Results:")
    print(search_result_df.to_string(index=False))

    card_id_to_add = input("\nEnter card ID to add to collection: ").strip()
    quantity_to_add = input("Enter quantity of card to add to collection (default 1): ").strip() or "1"

    curr = conn.cursor()
    try:
        curr.execute("INSERT INTO collection_cards (collection_id, card_id, quantity) VALUES (?, ?, ?)",
                     (collection_id, card_id_to_add, quantity_to_add))
        conn.commit()
        print(f"\nAdded {quantity_to_add}x card(s) to collection")
    except sqlite3.Error as e:
        print(f"Error adding card to collection: {e}")
    conn.close()


def update_deck():
    print("Updating a deck")

    view_decks()

    deck_id_to_update = input("Enter deck ID to update: ").strip()

    conn = get_db_connection()

    # Make sure the deck does in fact exist
    deck_info = pd.read_sql("SELECT * FROM decks WHERE deck_id = ?", conn, params=(deck_id_to_update,))
    if deck_info.empty:
        print("Deck not found!")
        conn.close()
        return

    print("\nSelected decks current information:")
    print(deck_info.to_string(index=False))

    new_deck_name = input("\nEnter new deck name: ").strip()
    new_deck_format = input("Enter new deck format (standard, modern, commander, etc.): ").strip()
    new_deck_description = input("Enter new deck description: ").strip()

    curr = conn.cursor()

    if new_deck_name:
        curr.execute("UPDATE decks SET deck_name = ? WHERE deck_id = ?", (new_deck_name, deck_id_to_update))
    if new_deck_format:
        curr.execute("UPDATE decks SET format = ? WHERE deck_id = ?", (new_deck_format, deck_id_to_update))
    if new_deck_description:
        curr.execute("UPDATE decks SET description = ? WHERE deck_id = ?", (new_deck_description, deck_id_to_update))

    conn.commit()
    conn.close()

    print("Deck successfully successfully!")


def update_quantity_of_card_in_deck():
    print("Updating quantity of card in deck")

    view_decks()

    deck_to_update_id = input("\nEnter deck ID: ").strip()

    # Get the decks current contents
    conn = get_db_connection()
    query = """
            SELECT deck_cards.card_id, cards.name, deck_cards.quantity
            FROM deck_cards
                     JOIN cards ON deck_cards.card_id = cards.card_id
            WHERE deck_cards.deck_id = ? \
            """

    deck_contents_df = pd.read_sql(query, conn, params=(deck_to_update_id,))

    if deck_contents_df.empty:
        print("This deck is currently empty. Add cards to it first!")
        conn.close()
        return

    print("\nCards in deck:")
    print(deck_contents_df.to_string(index=False))

    card_id_to_update = input("\nEnter card ID to update quantity of: ").strip()
    new_quantity = input("Enter new quantity of card: ").strip()

    curr = conn.cursor()
    curr.execute("UPDATE deck_cards SET quantity = ? WHERE card_id = ? AND deck_id = ?",
                 (new_quantity, card_id_to_update, deck_to_update_id))
    conn.commit()
    conn.close()

    print(f"Quantity of card {card_id_to_update} successfully updated to {new_quantity}!")


def delete_deck():
    print("\nDelete a deck")

    view_decks()

    deck_id_to_delete = input("Enter deck ID to delete: ").strip()
    confirm_choice = input("Are you sure you want to delete this deck? (yes/no): ").strip().lower()

    if confirm_choice != "yes":
        print("Deletion cancelled!")
        return

    conn = get_db_connection()
    curr = conn.cursor()

    curr.execute("DELETE FROM decks WHERE deck_id = ?", (deck_id_to_delete,))
    conn.commit()
    conn.close()

    print(f"Deck with ID {deck_id_to_delete} successfully deleted!")


def remove_card_from_deck():
    print("\nRemove a card from a deck")

    view_decks()

    deck_to_remove_from_id = input("Enter deck ID to remove card from: ").strip()

    # get deck contents
    conn = get_db_connection()
    query = """
            SELECT deck_cards.card_id, cards.name, deck_cards.quantity
            FROM deck_cards
                     JOIN cards ON deck_cards.card_id = cards.card_id
            WHERE deck_cards.deck_id = ? \
            """

    deck_contents_df = pd.read_sql(query, conn, params=(deck_to_remove_from_id,))

    if deck_contents_df.empty:
        print("This deck is currently empty. Add cards to it first!")
        conn.close()
        return

    print("\nCards in deck:")
    print(deck_contents_df.to_string(index=False))

    card_id_to_remove = input("\nEnter card ID to remove from deck: ").strip()

    curr = conn.cursor()
    curr.execute("DELETE FROM deck_cards WHERE card_id = ? AND deck_id = ?",
                 (card_id_to_remove, deck_to_remove_from_id))
    conn.commit()
    conn.close()

    print(f"Card with ID {card_id_to_remove} successfully removed from deck!")


def delete_collection():
    print("\nDelete a collection")

    view_collections()

    collection_id_to_delete = input("Enter collection ID to delete: ").strip()
    confirm_choice = input(
        f"Are you sure you want to delete collection {collection_id_to_delete}? (yes/no): ").strip().lower()

    if confirm_choice != "yes":
        print("Deletion cancelled!")
        return

    conn = get_db_connection()
    curr = conn.cursor()

    curr.execute("DELETE FROM collections WHERE collection_id = ?", (collection_id_to_delete,))
    conn.commit()
    conn.close()

    print(f"Collection with ID {collection_id_to_delete} successfully deleted!")

def show_main_menu():
    """Loop for main menu options."""
    print("MAGIC: THE GATHERING COLLECTION AND DECK MANAGER")
    print("*"*40)
    while True:
        print("\nMain Menu:")
        print("1. Search for cards")
        print("2. View all decks")
        print("3. View contents of deck")
        print("4. View all collections")
        print("5. View contents of collection")
        print("6. Create a new deck")
        print("7. Add a card to a deck")
        print("8. Create a new collection")
        print("9. Add a card to a collection")
        print("10. Update deck information")
        print("11. Update quantity of card in deck")
        print("12. Delete a deck")
        print("13. Remove a card from a deck")
        print("14. Delete a collection")
        print("\n15. Exit")

        menu_choice = input("Enter your choice: ").strip()

        if menu_choice == "1":
            card_search()
        elif menu_choice == "2":
            view_decks()
        elif menu_choice == "3":
            view_contents_of_deck()
        elif menu_choice == "4":
            view_collections()
        elif menu_choice == "5":
            view_contents_of_collection()
        elif menu_choice == "6":
            create_deck()
        elif menu_choice == "7":
            add_cards_to_deck()
        elif menu_choice == "8":
            create_collection()
        elif menu_choice == "9":
            add_card_to_collection()
        elif menu_choice == "10":
            update_deck()
        elif menu_choice == "11":
            update_quantity_of_card_in_deck()
        elif menu_choice == "12":
            delete_deck()
        elif menu_choice == "13":
            remove_card_from_deck()
        elif menu_choice == "14":
            delete_collection()
        elif menu_choice == "15":
            print("\nExiting")
            break
        else:
            print("Invalid choice. Please please enter a valid input option.")

        input("\nPress Enter to continue...")

if __name__ == "__main__":
    show_main_menu()


