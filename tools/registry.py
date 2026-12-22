"""Declare each callable tool once. Its schema also validates incoming arguments."""

from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ConfigDict, Field

from tools.retrieval import define_term, list_marriage_countries, lookup_country, search_knowledge


@dataclass(frozen=True)
class Tool:
    description: str
    inputs: type[BaseModel]
    run: Callable

    def declaration(self, name):
        return {
            "name": name,
            "description": self.description,
            "parameters": self.inputs.model_json_schema(),
        }


class Inputs(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Query(Inputs):
    query: str = Field(min_length=2, max_length=200, description="English search keywords")


class Term(Inputs):
    term: str = Field(min_length=2, max_length=60, description="One term, such as non-binary")


class Country(Inputs):
    country: str = Field(min_length=2, max_length=60, description="Country name in English")
    topic: str = Field(min_length=2, max_length=100, description="Such as same-sex marriage")


class Region(Inputs):
    region: str = Field(min_length=2, max_length=30,
                        description="Asia, Europe, Africa, Americas, Oceania or all")


TOOLS: dict[str, Tool] = {
    "search_knowledge": Tool("Search the sources for LGBT rights, laws and concepts.",
                             Query, search_knowledge),
    "define_term": Tool("Look up the definition of a gender or orientation term.",
                        Term, define_term),
    "lookup_country": Tool("Look up LGBT law in one named country.", Country, lookup_country),
    "list_marriage_countries": Tool("List where same-sex marriage is legal, by region.",
                                    Region, list_marriage_countries),
}
