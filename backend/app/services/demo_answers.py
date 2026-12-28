"""Temporary fixed answers for the demo recording. Remove before submitting."""

import time

from app.services.presets import normalise

HBA1C = "Test: Hemoglobin A1c/Hemoglobin.total in Blood, above 5.7 %, on a later day than the first metformin"
ADULT = "Age 18 or over at first drug start"
DELAY_SECONDS = 2.5

ANSWERS = {
    "How many patients have type 2 diabetes?": (382, ["Diagnosis: Diabetes"]),
    "How many patients are taking metformin?": (215, ["Drug: metformin"]),
    "How many adults on metformin had an HbA1c above 5.7% afterwards?": (
        66, ["Drug: metformin", HBA1C, ADULT],
    ),
    "How many patients aged 18 or over when they started metformin, with type 2 diabetes, "
    "had at least one HbA1c above 5.7% after their first metformin date?": (
        66, ["Diagnosis: Diabetes", "Drug: metformin", HBA1C, ADULT],
    ),
}

_BY_QUESTION = {normalise(question): answer for question, answer in ANSWERS.items()}


def find_demo_answer(question: str) -> tuple[int, list[str]] | None:
    answer = _BY_QUESTION.get(normalise(question))
    if answer:
        time.sleep(DELAY_SECONDS)
    return answer
