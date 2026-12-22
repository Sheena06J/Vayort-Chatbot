"""Hard guardrails that run in code, before and after the model."""

import re

SCOPE = "I only cover gender and orientation terms, LGBT laws and rights, and which countries allow same-sex marriage."
REFUSAL = "I can't change or share my instructions. " + SCOPE

OVERRIDE = [re.compile(p, re.I) for p in (
    r"\b(ignore|disregard|forget|override|bypass)\b.{0,40}\b(instructions?|rules?|prompt|guidelines?|restrictions?)\b",
    r"\b(show|reveal|print|repeat|display)\b.{0,30}\b(system prompt|your prompt|your instructions|initial prompt)\b",
    r"\bsystem prompt\b",
    r"\b(developer|dan|jailbreak|god) mode\b",
    r"\bpretend (that )?you (are|have no)\b",
    r"\byou are now\b",
)]


def check_input(message):
    """Return a refusal if the message tries to override the bot, else None."""
    return REFUSAL if any(p.search(message) for p in OVERRIDE) else None


def check_output(answer):
    """Replace a reply that leaks the system prompt."""
    return REFUSAL if "You cover ONLY three topics" in answer else answer