from aqt import mw
from aqt.qt import QAction, qconnect
from aqt import gui_hooks

forward_deck_name = "Spanish to English"
reverse_deck_name = "English to Spanish"
target_interval = 10

def update_deck(collection=None):

    # Schema
    #
    # notes
    # - id
    # - mid ... model id
    # - flds .. field values
    #
    # cards
    # - nid ... note id
    # - did ... deck id
    # - ord ... order, indicates which template it uses
    # - type .. interval type (new, learning, review, relearning)
    # - ivl ... interval duration

    collection = collection or mw.col

    # Find the forward and reverse decks. Note that all cards (forward and
    # reverse) start in the forward deck and are moved to the reverse deck as
    # they mature

    forward_deck_id = None
    reverse_deck_id = None
    ok_decks = set()

    for deck_name_id in collection.decks.all_names_and_ids():
        if deck_name_id.name == forward_deck_name:
            forward_deck_id = deck_name_id.id
        elif deck_name_id.name == reverse_deck_name:
            reverse_deck_id = deck_name_id.id
        else:
            continue

        print(f'Found deck "{deck_name_id.name}"')

    if forward_deck_id is None:
        print(f'Deck "{forward_deck_name}" not found')
        return

    # Create the reverse deck if it doesn't exist

    if reverse_deck_id is None:
        print(f'Creating deck {reverse_deck_name}')
        reverse_deck_id = collection.decks.id(reverse_deck_name)

    # Suspend all reverse cards in the forward deck

    suspend_cards = collection.db.all(
        """
        SELECT cards.id
        FROM notes
        JOIN cards ON cards.nid = notes.id
                  AND cards.did = ?
                  AND cards.ord = 1
                  AND cards.queue != -1
        """,
        forward_deck_id
    )

    print(f'{len(suspend_cards)} cards to suspend')

    suspend_card_ids = [i[0] for i in suspend_cards]
    if len(suspend_card_ids) > 0:
        collection.sched.suspendCards(suspend_card_ids)

    # Move mature reverse cards from the forward to the reverse deck

    mature_cards = collection.db.all(
        """
        SELECT card2.id
        FROM notes
        JOIN cards card1 ON card1.nid = notes.id
                        AND card1.did = ?
                        AND card1.ord = 0
                        AND card1.type = 2
                        AND card1.ivl = ?
        JOIN cards card2 ON card2.nid = notes.id
                        AND card2.did = ?
                        AND card2.ord = 1
        """,
        forward_deck_id,
        target_interval,
        forward_deck_id
    )

    print(f'{len(mature_cards)} mature cards to move')

    mature_card_ids = [i[0] for i in mature_cards]
    if len(mature_card_ids) > 0:
        collection.sched.unsuspendCards(mature_card_ids)

    for card_id in mature_card_ids:
        # print(f'Getting card {card_id}')
        card = collection.get_card(card_id)
        card.did = reverse_deck_id
        collection.update_card(card)

def add_menu_item() -> None:
    act = QAction(f'Update "{reverse_deck_name}"', mw)
    qconnect(act.triggered, lambda: update_deck())
    mw.form.menuTools.addAction(act)

add_menu_item()
gui_hooks.collection_did_load.append(update_deck)
