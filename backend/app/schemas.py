from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Filters(BaseModel):
    """What can be asked. Unknown fields are rejected, so a typo cannot widen a count."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, coerce_numbers_to_str=True)

    condition: str | None = Field(None, min_length=1, max_length=200)
    drug: str | None = Field(None, min_length=1, max_length=200)
    lab: str | None = Field(None, min_length=1, max_length=40)
    above: float | None = Field(None, strict=True, allow_inf_nan=False)
    below: float | None = Field(None, strict=True, allow_inf_nan=False)
    min_age: float | None = Field(None, strict=True, allow_inf_nan=False, ge=0, le=120)
    max_age: float | None = Field(None, strict=True, allow_inf_nan=False, ge=0, le=120)
    after_first_drug: bool = False

    @model_validator(mode="after")
    def check_combination(self):
        if not (self.condition or self.drug or self.lab):
            raise ValueError("Give at least one of condition, drug or lab.")
        if (self.above is not None or self.below is not None) and not self.lab:
            raise ValueError("above and below need a lab.")
        if self.after_first_drug and not (self.drug and self.lab):
            raise ValueError("after_first_drug needs both a drug and a lab.")
        if self.min_age is not None and self.max_age is not None and self.min_age > self.max_age:
            raise ValueError("min_age cannot be greater than max_age.")
        if self.above is not None and self.below is not None and self.above >= self.below:
            raise ValueError("above must be smaller than below.")
        return self


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class Option(BaseModel):
    value: str
    label: str


class Options(BaseModel):
    """What the dropdowns can offer."""

    conditions: list[Option]
    drugs: list[Option]
    labs: list[Option]


class CountResult(BaseModel):
    status: Literal["ok", "refused", "unsupported"]
    message: str
    count: int | None = None
    understood: list[str] = []
    filters: Filters | None = None
