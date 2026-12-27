import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.config import GEMINI_API_KEY, MIN_COUNT
from app.database import get_session
from app.schemas import CountResult, Filters, Option, Options, Question
from app.services.counting import count_patients
from app.services.translator import TranslationError, translate
from app.services.vocabulary import Vocabulary, load_vocabulary

router = APIRouter()
logger = logging.getLogger("uvicorn.error")


def describe(filters: Filters, vocabulary: Vocabulary) -> list[str]:
    """Say in words what will be counted, built from the filters and not by the model."""
    lines = []
    if filters.condition:
        name = vocabulary.conditions.get(filters.condition, filters.condition)
        lines.append(f"Diagnosis: {name}")
    if filters.drug:
        lines.append(f"Drug: {filters.drug}")
    if filters.lab:
        name, unit = vocabulary.labs.get(filters.lab, (filters.lab, None))
        line = f"Test: {name}"
        for word, limit in (("above", filters.above), ("below", filters.below)):
            if limit is not None:
                line += f", {word} {limit:g}{' ' + unit if unit else ''}"
        if filters.after_first_drug:
            line += f", on a later day than the first {filters.drug}"
        lines.append(line)

    if filters.min_age is not None or filters.max_age is not None:
        when = "first drug start" if filters.drug else "first diagnosis" if filters.condition else "the test"
        limits = []
        if filters.min_age is not None:
            limits.append(f"{filters.min_age:g} or over")
        if filters.max_age is not None:
            limits.append(f"{filters.max_age:g} or under")
        lines.append(f"Age {' and '.join(limits)} at {when}")
    return lines


def run_count(session: Session, filters: Filters, vocabulary: Vocabulary) -> CountResult:
    logger.info("Counting: %s", filters.model_dump(exclude_none=True))
    count = count_patients(session, filters)
    # The number itself is not logged when it is too small to show.
    logger.info("Count result: %s", count if count >= MIN_COUNT else f"under {MIN_COUNT}")
    understood = describe(filters, vocabulary)
    if count < MIN_COUNT:
        return CountResult(
            status="refused",
            message=f"Count is under {MIN_COUNT}, so it cannot be shown.",
            understood=understood,
            filters=filters,
        )
    return CountResult(
        status="ok",
        message=f"{count} patients",
        count=count,
        understood=understood,
        filters=filters,
    )


def unsupported(reason: str) -> CountResult:
    logger.info("Unsupported: %s", reason)
    return CountResult(status="unsupported", message=reason[:200])


def unknown_term(filters: Filters, vocabulary: Vocabulary) -> str | None:
    """Catch a code or name that the model made up."""
    if filters.condition and filters.condition not in vocabulary.conditions:
        return "That condition was not found in the data."
    if filters.drug and not vocabulary.has_drug(filters.drug):
        return "That drug was not found in the data."
    if filters.lab and filters.lab not in vocabulary.labs:
        return "That lab test was not found in the data."
    return None


def by_label(pairs) -> list[Option]:
    options = [Option(value=value, label=label) for value, label in pairs]
    return sorted(options, key=lambda option: option.label.lower())


@router.get("/options", response_model=Options)
def options(session: Session = Depends(get_session)):
    vocabulary = load_vocabulary(session)
    return Options(
        conditions=by_label(vocabulary.conditions.items()),
        drugs=by_label((name, name) for name in vocabulary.drugs),
        labs=by_label(
            (code, f"{name} ({unit})" if unit else name)
            for code, (name, unit) in vocabulary.labs.items()
        ),
    )


@router.post("/count", response_model=CountResult)
def count(filters: Filters, session: Session = Depends(get_session)):
    return run_count(session, filters, load_vocabulary(session))


@router.post("/ask", response_model=CountResult)
def ask(body: Question, session: Session = Depends(get_session)):
    if not GEMINI_API_KEY:
        raise HTTPException(503, "Plain-English questions are off. Set GEMINI_API_KEY in backend/.env")

    logger.info("POST /ask question=%r", body.question)
    try:
        vocabulary = load_vocabulary(session)
        result = translate(body.question, vocabulary)
    except TranslationError as error:
        logger.error("Translation failed: %s", error)
        raise HTTPException(502, f"The language model request failed. {error}")
    except Exception as error:
        logger.exception("/ask failed")
        raise HTTPException(500, f"Server error. {type(error).__name__}: {error}")

    if "unsupported" in result:
        return unsupported(str(result["unsupported"]))
    try:
        filters = Filters(**{key: value for key, value in result.items() if value is not None})
    except ValidationError as error:
        logger.error("Filters rejected: %s", error)
        return unsupported("I could not turn that into a supported query.")

    problem = unknown_term(filters, vocabulary)
    return unsupported(problem) if problem else run_count(session, filters, vocabulary)
