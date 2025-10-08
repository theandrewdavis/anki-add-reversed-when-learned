from aqt import mw
from aqt.qt import QAction, qconnect
from aqt import gui_hooks

target_deck_name = "Spanish 1000 Words"
target_model_name = "Basic (and reversed card)"
target_interval = 30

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

    for deck_name_id in collection.decks.all_names_and_ids():
        if deck_name_id.name != target_deck_name:
            print(f'Skipping deck "{deck_name_id.name}"')
            continue

        # Check that all cards in the deck use a model named
        # "Basic (and reversed card)" that has two templates

        model_ids = collection.db.list(
            """
            SELECT DISTINCT notes.mid
            FROM cards
            JOIN notes ON cards.nid = notes.id
            WHERE cards.did = ?
            """,
            deck_name_id.id
        )

        if len(model_ids) != 1:
            print(f'Deck uses {len(model_ids)}, expected 1')
            continue

        model = collection.models.get(model_ids[0])
        if model["name"] != target_model_name:
            print((f'Deck uses model named "{model["name"]}", '
                   f'expected "{target_model_name}"'
                 ))
            continue

        templates = model.get("tmpls", [])
        if len(templates) != 2:
            print((f'Model {target_deck_name} has {len(templates)} templates, '
                   f'expected 2'
                 ))
            continue

        # Find each pair of cards in the deck that are associated with the same
        # note

        card_info = collection.db.all(
            """
            SELECT card1.type, card1.ivl, card2.id, notes.flds
            FROM notes
            JOIN cards card1 ON card1.nid = notes.id
                            AND card1.did = ?
                            AND card1.ord = 0
            JOIN cards card2 ON card2.nid = notes.id
                            AND card2.did = ?
                            AND card2.ord = 1
            """,
            deck_name_id.id,
            deck_name_id.id
        )

        # Card types:
        #   0: new, card has never been studied
        #   1: learning, the card will be due in minutes or hours
        #   2: review, the card will be due in days
        #   3: relearning, the card used to be in review but was failed

        cards_to_suspend = []
        cards_to_unsuspend = []

        for card1_type, card1_interval, card2_id, fields in card_info:
            values = (fields or "").split("\x1f")
            if card1_type == 2 and card1_interval >= target_interval:
                # print(f'Unsuspending: type {card1_type} value {values[0]}')
                cards_to_unsuspend.append(card2_id)
            elif card1_type == 3:
                # print(f'Unsuspending: type {card1_type} value {values[0]}')
                cards_to_unsuspend.append(card2_id)
            else:
                # print(f'  Suspending: type {card1_type} value {values[0]}')
                cards_to_suspend.append(card2_id)

        print((f'Suspending {len(cards_to_suspend)} cards, unsuspending '
               f'{len(cards_to_unsuspend)} cards'
             ))

        collection.sched.suspendCards(cards_to_suspend)
        collection.sched.unsuspendCards(cards_to_unsuspend)

        print((f'Suspended {len(cards_to_suspend)} cards, unsuspended '
               f'{len(cards_to_unsuspend)} cards'
             ))

def add_menu_item() -> None:
    act = QAction(f'Update "{target_deck_name}"', mw)
    qconnect(act.triggered, lambda: update_deck())
    mw.form.menuTools.addAction(act)

add_menu_item()
gui_hooks.collection_did_load.append(update_deck)
