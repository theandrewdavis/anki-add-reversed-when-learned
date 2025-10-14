Anki addon that looks for a deck named "Spanish 1000 Words" and suspends all reversed cards (English to Spanish) in the deck. The cards are unsuspended when their matching forward card (Spanish to English) has been learned and has a review interval of at least 30 days. The unsuspend only happens when Anki is restarted or when manually triggered from the Tools menu bar.

To install:
- Open in the menu bar: Tools > Add-ons
- Install from file...
- Choose AddReverseWhenLearned.ankiaddon
- Restart Anki


Create addon file:
```
zip -r AddReversedWhenLearned.ankiaddon __init__.py manifest.json
```

