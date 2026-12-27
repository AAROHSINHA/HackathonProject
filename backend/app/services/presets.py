"""Ready-made filters for the example questions, so they work without the language model.

Only the filters are stored. The count is always read from the database.
Empty PRESETS to send every question to the model.
"""

RESEARCH = {
    "condition": "44054006",
    "drug": "metformin",
    "min_age": 18,
    "lab": "4548-4",
    "above": 5.7,
    "after_first_drug": True,
}

PRESETS = {
    "How many patients have type 2 diabetes?": {"condition": "44054006"},
    "How many patients are taking metformin?": {"drug": "metformin"},
    "How many adults on metformin had an HbA1c above 5.7% afterwards?": {
        key: value for key, value in RESEARCH.items() if key != "condition"
    },
    "How many patients aged 18 or over when they started metformin, with type 2 diabetes, "
    "had at least one HbA1c above 5.7% after their first metformin date?": RESEARCH,
}


def normalise(question: str) -> str:
    """Ignore capitals, extra spaces and the closing question mark."""
    return " ".join(question.lower().split()).rstrip("?. ")


_BY_QUESTION = {normalise(question): filters for question, filters in PRESETS.items()}


def find_preset(question: str) -> dict | None:
    return _BY_QUESTION.get(normalise(question))
