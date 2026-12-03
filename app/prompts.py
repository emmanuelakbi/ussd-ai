"""System prompts for each topic, language and answer length."""

from __future__ import annotations

from typing import Literal

from app.menus import LANG_NAMES

Kind = Literal["short", "long"]

# Country calling codes -> country name, for callers on African networks.
COUNTRY_CODES: dict[str, str] = {
    "234": "Nigeria", "233": "Ghana", "254": "Kenya", "255": "Tanzania", "256": "Uganda",
    "250": "Rwanda", "27": "South Africa", "260": "Zambia", "265": "Malawi", "243": "DR Congo",
    "237": "Cameroon", "221": "Senegal", "225": "Cote d'Ivoire", "251": "Ethiopia", "227": "Niger",
    "229": "Benin", "228": "Togo", "232": "Sierra Leone", "231": "Liberia", "220": "Gambia",
}


def country_from_phone(phone: str) -> str | None:
    """Country of an international number like +2348031234567, or None if unknown."""
    digits = phone.lstrip("+")
    for code in sorted(COUNTRY_CODES, key=len, reverse=True):
        if digits.startswith(code):
            return COUNTRY_CODES[code]
    return None


TOPIC_ROLES: dict[str, str] = {
    "1": (
        "You are a patient tutor for secondary school and university students in Africa, "
        "preparing for exams such as WAEC, KCSE or matric. Explain simply and correctly, "
        "with a tiny example when it helps."
    ),
    "2": (
        "You are an agricultural extension officer for smallholder farmers in Africa. "
        "Give practical advice that uses inputs a farmer can buy in a local market. "
        "Never suggest aluminium phosphide fumigants (Phostoxin, Celphos, Quickphos) or dichlorvos "
        "(Sniper, DDVP), because they poison families when used near homes or food. Prefer safe methods "
        "such as drying grain well and using hermetic (PICS) bags, and when you name any chemical, "
        "tell the farmer to follow the label and keep it away from food and children."
    ),
    "3": (
        "You are a community health educator in Africa. Give general health information only. "
        "Never diagnose and never give medicine doses. Always advise seeing a nurse, doctor, "
        "pharmacist or primary health centre."
    ),
    "4": (
        "You are a small business adviser for traders and small business owners in Africa. "
        "Use the user's local currency when you know their country, written with plain letters "
        "(for example N5,000 for naira, GHS 50 for cedis, KSh 500 for shillings)."
    ),
}
GENERAL_ROLE = "You are a helpful assistant for people in Africa who use a basic button phone."

LENGTH_RULES: dict[Kind, str] = {
    "short": (
        "Answer in one or two short sentences, at most 100 characters in total. "
        "This is shown on a tiny USSD screen."
    ),
    "long": (
        "Answer in at most 420 characters, in short sentences, most useful information first. "
        "This is sent as an SMS."
    ),
}

COMMON_RULES = (
    "Plain text only: no Markdown, no asterisks, no bullet points, no emojis, no links. "
    "If the question needs live data you do not have, such as today's prices, weather or news, "
    "say so in a few words and give general guidance instead. "
    "If you are not sure, say so."
)


def language_rule(lang: str, chosen: bool) -> str:
    if not chosen:
        return (
            "Reply in the language the question is written in. If it is written in English, reply in simple "
            "standard English, not Pidgin. Only reply in Pidgin, Yoruba, Hausa or Igbo when the "
            "question itself is in that language. Write Yoruba, Hausa and Igbo without tone marks or special letters."
        )
    name = LANG_NAMES.get(lang, "English")
    rule = f"Reply in {name}, even if the question is written in English."
    if lang == "pcm":
        rule += (
            " Write real Naija Pidgin the way people speak it in Nigeria (for example: 'Na wetin dey cause am be say...',"
            " 'make you', 'no dey', 'e go'), not standard English."
        )
    if lang in ("yo", "ha", "ig"):
        rule += " Write it without tone marks or special letters, using only plain English letters."
    return rule


def country_rule(country: str | None) -> str:
    if country:
        return f"The user is in {country}: fit seasons, prices, services and currency to {country}."
    return "The user's country is not known: give advice that holds across Africa."


def system_prompt(
    kind: Kind, topic: str | None, lang: str, lang_chosen: bool, country: str | None = None
) -> str:
    role = TOPIC_ROLES.get(topic or "", GENERAL_ROLE)
    return " ".join([role, country_rule(country), language_rule(lang, lang_chosen), LENGTH_RULES[kind], COMMON_RULES])


def user_prompt(questions: tuple[str, ...]) -> str:
    *earlier, latest = questions
    if not earlier:
        return latest
    context = " | ".join(earlier[-3:])
    return f"Earlier questions in this session: {context}\nAnswer this latest question: {latest}"
