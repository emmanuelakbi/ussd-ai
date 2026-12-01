"""Every fixed screen in English, Nigerian Pidgin, Yoruba, Hausa and Igbo.

Yoruba, Hausa and Igbo are written without tone marks or special letters so they stay
GSM-7 (Requirement 2.4). Translations need a native-speaker check: see docs/TRANSLATIONS.md.
"""

from __future__ import annotations

from dataclasses import dataclass

LANG_CODES = ("en", "pcm", "yo", "ha", "ig")
LANG_NAMES = {
    "en": "English",
    "pcm": "Nigerian Pidgin",
    "yo": "Yoruba",
    "ha": "Hausa",
    "ig": "Igbo",
}
# Key pressed on the language menu -> language code.
LANG_KEYS = {"1": "en", "2": "pcm", "3": "yo", "4": "ha", "5": "ig"}
TOPIC_KEYS = ("1", "2", "3", "4")

LANGUAGE_MENU = "Language / Ede / Harshe / Asusu\n1. English\n2. Pidgin\n3. Yoruba\n4. Hausa\n5. Igbo\n0. Back"


@dataclass(frozen=True)
class Menu:
    main: str
    topics: dict[str, str]  # topic key -> short topic name
    ask: str  # "{topic}: type your question"
    follow_up: str
    home: str  # "00. Main menu"
    options: str  # shown under an answer
    invalid: str
    empty: str
    sms_sent: str
    sms_failed: str
    exit: str
    slow: str
    emergency: str


MENUS: dict[str, Menu] = {
    "en": Menu(
        main="USSD-AI: ask anything, no data needed\n1. Study help\n2. Farming\n3. Health\n4. Business & money\n5. Language",
        topics={"1": "Study help", "2": "Farming", "3": "Health", "4": "Business & money"},
        ask="{topic}: type your question",
        follow_up="Type your next question",
        home="00. Main menu",
        options="1. Full answer by SMS\n2. Ask more\n0. Exit",
        invalid="Invalid choice. Try again.",
        empty="Please type a question.",
        sms_sent="Full answer sent by SMS. Thank you for using USSD-AI. Dial again anytime.",
        sms_failed="Sorry, we could not send the SMS now. Dial again to retry.",
        exit="Thank you for using USSD-AI. Dial again anytime.",
        slow="Network is slow, the answer did not come.\n3. Try again\n0. Exit",
        emergency="EMERGENCY: Call 112 now (free) or go to the nearest hospital. Do not wait.",
    ),
    "pcm": Menu(
        main="USSD-AI: ask anything, no data\n1. Book & school\n2. Farm work\n3. Health\n4. Business & money\n5. Language",
        topics={"1": "Book & school", "2": "Farm work", "3": "Health", "4": "Business & money"},
        ask="{topic}: type wetin you wan ask",
        follow_up="Type the next thing wey you wan ask",
        home="00. Main menu",
        options="1. Full answer for SMS\n2. Ask another one\n0. Comot",
        invalid="Wrong number. Try again.",
        empty="Abeg type your question.",
        sms_sent="We don send the full answer for SMS. Thank you! Dial again anytime.",
        sms_failed="Sorry, SMS no go now. Dial again try am.",
        exit="Thank you say you use USSD-AI. Dial again anytime.",
        slow="Network dey slow, answer no come.\n3. Try again\n0. Comot",
        emergency="EMERGENCY: Call 112 now (e free) or go nearest hospital sharp sharp.",
    ),
    "yo": Menu(
        main="USSD-AI: beere ohunkohun, ko si data\n1. Eko\n2. Ise agbe\n3. Ilera\n4. Owo ati okoowo\n5. Ede",
        topics={"1": "Eko", "2": "Ise agbe", "3": "Ilera", "4": "Owo ati okoowo"},
        ask="{topic}: te ibeere re",
        follow_up="Te ibeere re to kan",
        home="00. Pada si ibere",
        options="1. Idahun kikun lori SMS\n2. Beere si\n0. Jade",
        invalid="Asayan ko tona. Gbiyanju lekan si.",
        empty="Jowo te ibeere re.",
        sms_sent="A ti fi idahun kikun ranse lori SMS. E se! Pe wa nigbakugba.",
        sms_failed="Ma binu, a ko le fi SMS ranse bayi. Gbiyanju lekan si.",
        exit="E se fun lilo USSD-AI. Pe wa nigbakugba.",
        slow="Netiwoki n lora, idahun ko de.\n3. Gbiyanju lekan si\n0. Jade",
        emergency="PAJAWIRI: Pe 112 bayi (ofe) tabi lo si ile iwosan to sunmo julo.",
    ),
    "ha": Menu(
        main="USSD-AI: tambayi komai, babu data\n1. Karatu\n2. Noma\n3. Lafiya\n4. Kasuwanci da kudi\n5. Harshe",
        topics={"1": "Karatu", "2": "Noma", "3": "Lafiya", "4": "Kasuwanci da kudi"},
        ask="{topic}: rubuta tambayarka",
        follow_up="Rubuta tambayarka ta gaba",
        home="00. Babban menu",
        options="1. Cikakkiyar amsa ta SMS\n2. Kara tambaya\n0. Fita",
        invalid="Zabin ba daidai ba. Sake gwadawa.",
        empty="Don Allah rubuta tambaya.",
        sms_sent="An aika cikakkiyar amsa ta SMS. Mun gode! Kira kowane lokaci.",
        sms_failed="Yi hakuri, ba a iya aika SMS yanzu ba. Sake gwadawa.",
        exit="Mun gode da amfani da USSD-AI. Kira kowane lokaci.",
        slow="Network yana jinkiri, amsa ba ta zo ba.\n3. Sake gwadawa\n0. Fita",
        emergency="GAGGAWA: Kira 112 yanzu (kyauta) ko je asibiti mafi kusa.",
    ),
    "ig": Menu(
        main="USSD-AI: juo ihe obula, enweghi data\n1. Agumakwukwo\n2. Oru ugbo\n3. Ahuike\n4. Azumahia na ego\n5. Asusu",
        topics={"1": "Agumakwukwo", "2": "Oru ugbo", "3": "Ahuike", "4": "Azumahia na ego"},
        ask="{topic}: dee ajuju gi",
        follow_up="Dee ajuju gi ozo",
        home="00. Menu isi",
        options="1. Azaza zuru oke na SMS\n2. Juo ozo\n0. Puo",
        invalid="Nhoro ezighi ezi. Nwaa ozo.",
        empty="Biko dee ajuju.",
        sms_sent="Anyi ezigala gi azaza zuru oke na SMS. Daalu! Kpoo anyi oge obula.",
        sms_failed="Ndo, anyi enweghi ike iziga SMS ugbu a. Nwaa ozo.",
        exit="Daalu maka iji USSD-AI. Kpoo anyi oge obula.",
        slow="Netwoki di nwayo, azaza abiaghi.\n3. Nwaa ozo\n0. Puo",
        emergency="IHE MBEREDE: Kpoo 112 ugbu a (n'efu) ma o bu gaa ulo ogwu kacha nso.",
    ),
}


def static_screens() -> list[tuple[str, str, str]]:
    """Every fixed screen as (language, name, full body). Used by the screen audit."""
    screens: list[tuple[str, str, str]] = [("all", "language_menu", LANGUAGE_MENU)]
    for code, m in MENUS.items():
        screens.append((code, "main", m.main))
        screens.append((code, "main_invalid", f"{m.invalid}\n{m.main}"))
        for key, name in m.topics.items():
            ask = f"{m.ask.format(topic=name)}\n{m.home}"
            screens.append((code, f"ask_{key}", ask))
            screens.append((code, f"ask_{key}_empty", f"{m.empty}\n{ask}"))
        screens.append((code, "follow_up", f"{m.follow_up}\n{m.home}"))
        screens.append((code, "follow_up_empty", f"{m.empty}\n{m.follow_up}\n{m.home}"))
        for name in ("sms_sent", "sms_failed", "exit", "slow", "emergency"):
            screens.append((code, name, getattr(m, name)))
        screens.append((code, "answer_options_invalid", f"{m.invalid}\n{m.options}"))
    return screens
