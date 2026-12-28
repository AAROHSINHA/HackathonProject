"""Counts patients matching a query. Only counts are ever shown.

Run this file on its own to query the CSVs already in the output folder.
"""

import json
import math
import re

import pandas as pd

from ingest import PROJECT_DIR

MIN_COUNT = 10
MAX_AGE = 120
REFUSAL = f"Count is under {MIN_COUNT}, so it cannot be shown."
LINE = "=" * 72

# The research question from the problem statement. Only the question and its filters
# are written here. The answer is always counted from the data.
RESEARCH_QUESTION = (
    "How many patients aged 18 or over when they started metformin, with type 2 diabetes,\n"
    "had at least one HbA1c above 5.7% after their first metformin date?"
)
RESEARCH_QUERY = {
    "condition": "44054006",
    "drug": "metformin",
    "min_age": 18,
    "lab": "4548-4",
    "above": 5.7,
    "after_first_drug": True,
}

TEXT_FIELDS = {"condition", "drug", "lab"}
NUMBER_FIELDS = {"min_age", "max_age", "above", "below"}
ALLOWED_FIELDS = TEXT_FIELDS | NUMBER_FIELDS | {"after_first_drug"}


def check_query(query):
    if not isinstance(query, dict):
        raise ValueError("The query must be a JSON object.")

    # An unknown field is an error, so a typo cannot silently widen the count.
    unknown = set(query) - ALLOWED_FIELDS
    if unknown:
        raise ValueError(f"Unknown field: {', '.join(sorted(unknown))}")

    for field in TEXT_FIELDS & set(query):
        value = query[field]
        if isinstance(value, bool) or not isinstance(value, (str, int)) or not str(value).strip():
            raise ValueError(f"{field} must be a name or code.")
    for field in NUMBER_FIELDS & set(query):
        value = query[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{field} must be a number.")
    for field in {"min_age", "max_age"} & set(query):
        if not 0 <= query[field] <= MAX_AGE:
            raise ValueError(f"{field} must be between 0 and {MAX_AGE}.")
    if query.get("min_age", 0) > query.get("max_age", MAX_AGE):
        raise ValueError("min_age cannot be greater than max_age.")
    if "above" in query and "below" in query and query["above"] >= query["below"]:
        raise ValueError("above must be smaller than below.")
    if not isinstance(query.get("after_first_drug", False), bool):
        raise ValueError("after_first_drug must be true or false.")

    if not TEXT_FIELDS & set(query):
        raise ValueError("Give at least one of condition, drug or lab.")
    if ("above" in query or "below" in query) and "lab" not in query:
        raise ValueError("above and below need a lab.")
    if query.get("after_first_drug") and not {"drug", "lab"} <= set(query):
        raise ValueError("after_first_drug needs both a drug and a lab.")


def match_condition(conditions, value):
    """Match a SNOMED code, or a name without its trailing bracket."""
    value = str(value).strip().lower()
    names = conditions["DESCRIPTION"].str.replace(r"\s*\([^()]*\)$", "", regex=True)
    return conditions[(conditions["CODE"] == value) | (names.str.lower() == value)]


def match_drug(medications, value):
    """Match a drug code, or a whole word in the generic name or description."""
    value = str(value).strip().lower()
    word = rf"\b{re.escape(value)}\b"
    named = medications["generic_name"].str.contains(word, na=False)
    described = medications["DESCRIPTION"].str.lower().str.contains(word, na=False)
    return medications[(medications["CODE"] == value) | named | described]


def require_match(found, field, value):
    if found.empty:
        raise ValueError(f"No {field} matching '{value}' exists in the data.")
    return found


def first_per_patient(df, date_column):
    return df.sort_values(date_column).drop_duplicates("PATIENT").set_index("PATIENT")


def within_age(df, query):
    keep = pd.Series(True, index=df.index)
    if "min_age" in query:
        keep &= df["age_at_event"] >= query["min_age"]
    if "max_age" in query:
        keep &= df["age_at_event"] <= query["max_age"]
    return df[keep]


def count_patients(tables, query):
    """Age is taken at the first drug start, else the first diagnosis, else the test."""
    check_query(query)
    groups = []
    first_drug = None

    if "drug" in query:
        matches = require_match(match_drug(tables["medications"], query["drug"]), "drug", query["drug"])
        first_drug = first_per_patient(matches, "START_DATE")
        groups.append(set(within_age(first_drug, query).index))

    if "condition" in query:
        matches = require_match(
            match_condition(tables["conditions"], query["condition"]), "condition", query["condition"]
        )
        found = first_per_patient(matches, "START")
        if "drug" not in query:
            found = within_age(found, query)
        groups.append(set(found.index))

    if "lab" in query:
        labs = tables["observations"]
        labs = require_match(labs[labs["CODE"] == str(query["lab"]).strip()], "lab test", query["lab"])
        if "above" in query:
            labs = labs[labs["value_num"] > query["above"]]
        if "below" in query:
            labs = labs[labs["value_num"] < query["below"]]
        if query.get("after_first_drug"):
            labs = labs[labs["OBS_DATE"] > labs["PATIENT"].map(first_drug["START_DATE"])]
        if "drug" not in query and "condition" not in query:
            labs = within_age(labs, query)
        groups.append(set(labs["PATIENT"]))

    return len(set.intersection(*groups))


def plain_words(text):
    """Ignore capitals, extra spaces and the final question mark."""
    return " ".join(text.lower().split()).rstrip(" ?")


def read_query(text):
    """The research question can be typed as it is. Anything else must be JSON."""
    if plain_words(text) == plain_words(RESEARCH_QUESTION):
        return RESEARCH_QUERY
    return json.loads(text)


def answer(tables, text):
    try:
        count = count_patients(tables, read_query(text))
    except json.JSONDecodeError:
        return {"error": "Type the research question above, or a query as one line of JSON."}
    except ValueError as error:
        return {"error": str(error)}

    if count < MIN_COUNT:
        return {"refused": REFUSAL}
    return {"count": count}


def show_answer(result):
    print(f"\n  {json.dumps(result)}\n")
    print(LINE)


def show_research_question(tables):
    query = json.dumps(RESEARCH_QUERY)
    print(f"\n{LINE}\nRESEARCH QUESTION\n{LINE}\n")
    print(RESEARCH_QUESTION)
    print(f"\nQuery:\n{query}\n\nAnswer:")
    show_answer(answer(tables, query))


def query_loop(tables):
    show_research_question(tables)
    print("\nType the research question, or a query as one line of JSON.")
    print("Press Enter on an empty line to quit.")
    while True:
        try:
            text = input("\nQUERY> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            break
        show_answer(answer(tables, text))


def load_output(out_dir):
    date_columns = {
        "conditions": ["START"],
        "medications": ["START_DATE"],
        "observations": ["OBS_DATE"],
    }
    tables = {}
    for name, dates in date_columns.items():
        df = pd.read_csv(out_dir / f"{name}_clean.csv", dtype={"CODE": str}, low_memory=False)
        for column in dates:
            df[column] = pd.to_datetime(df[column])
        tables[name] = df
    return tables


if __name__ == "__main__":
    query_loop(load_output(PROJECT_DIR / "output"))
