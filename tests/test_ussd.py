import asyncio

from hypothesis import given
from hypothesis import strategies as st

from app import gsm
from app.menus import MENUS
from app.ussd import ANSWER_MAX, render, resolve
from tests.conftest import FakeAI, Sent


def run(chain, ai=None, sms=None, phone="+2340001234567"):
    return asyncio.run(render(resolve(chain), ai or FakeAI(), sms or Sent(), phone))


# ---------- resolve: transitions ----------

def test_empty_chain_is_main_menu():
    assert resolve("").screen == "MAIN"


def test_topic_then_question_then_answer():
    s = resolve("1*What is osmosis")
    assert (s.screen, s.topic, s.questions) == ("ANSWER", "1", ("What is osmosis",))


def test_invalid_main_choice_stays_on_main():
    s = resolve("9")
    assert s.screen == "MAIN" and s.note == "invalid"


def test_language_choice_sticks():
    s = resolve("5*3*2")
    assert (s.screen, s.lang, s.lang_chosen, s.topic) == ("ASK", "yo", True, "2")


def test_language_back():
    assert resolve("5*0").screen == "MAIN"


def test_empty_question_asks_again():
    s = resolve("1*")
    assert s.screen == "ASK" and s.note == "empty"


def test_follow_up_keeps_earlier_questions():
    s = resolve("2*Why are my cassava leaves yellow*2*What fertiliser should I use")
    assert s.screen == "ANSWER"
    assert s.questions == ("Why are my cassava leaves yellow", "What fertiliser should I use")


def test_answer_options():
    assert resolve("1*q*1").screen == "SMS_SENT"
    assert resolve("1*q*0").screen == "EXIT"
    assert resolve("1*q*3").screen == "ANSWER"
    assert resolve("1*q*7").note == "invalid"


def test_double_zero_goes_home_and_keeps_language():
    s = resolve("5*4*1*q*00")
    assert (s.screen, s.lang, s.questions) == ("MAIN", "ha", ())


def test_terminal_screens_ignore_more_input():
    assert resolve("1*q*0*1*2").screen == "EXIT"


# ---------- render: screens ----------

def test_main_menu_screen():
    reply = run("")
    assert reply.kind == "CON" and reply.body == MENUS["en"].main


def test_answer_screen_has_short_answer_and_options():
    ai = FakeAI("Osmosis is water moving through a membrane. " * 10)
    reply = run("1*What is osmosis", ai=ai)
    assert reply.kind == "CON"
    answer, options = reply.body.split("\n", 1)
    assert gsm.gsm_length(answer) <= ANSWER_MAX
    assert options == MENUS["en"].options
    assert ai.calls[0][0] == "short"


def test_answer_in_chosen_language_uses_that_menu():
    ai = FakeAI("Omi n gba inu awo kọja.")
    reply = run("5*3*1*Kini osmosis", ai=ai)
    assert reply.body.endswith(MENUS["yo"].options)
    assert ai.calls[0][2:4] == ("yo", True)


def test_sms_option_sends_long_answer(sent):
    ai = FakeAI("Long answer. " * 60)
    reply = run("1*What is osmosis*1", ai=ai, sms=sent)
    assert reply.kind == "END" and reply.body == MENUS["en"].sms_sent
    to, message = sent.messages[0]
    assert to == "+2340001234567"
    assert len(gsm.split_sms(message)) <= 3
    assert ai.calls[0][0] == "long"


def test_sms_failure_is_reported():
    reply = run("1*q*1", sms=Sent(ok=False))
    assert reply.kind == "END" and reply.body == MENUS["en"].sms_failed


def test_slow_ai_offers_retry():
    reply = run("1*q", ai=FakeAI(fail=True))
    assert reply.kind == "CON" and reply.body == MENUS["en"].slow


def test_emergency_skips_ai():
    ai = FakeAI()
    reply = run("3*my father is not breathing", ai=ai)
    assert reply.kind == "END" and "112" in reply.body
    assert ai.calls == []


def test_exit():
    reply = run("1*q*0")
    assert reply.kind == "END" and reply.body == MENUS["en"].exit


# ---------- property: any chain gives a valid screen (Requirement 5) ----------

TOKENS = st.one_of(
    st.sampled_from(["", "0", "00", "1", "2", "3", "4", "5", "6", "9", "#", " "]),
    st.text(max_size=60).map(lambda t: t.replace("*", " ")),
)
NASTY_AI = st.text(min_size=1, max_size=600) | st.just("## **Bold** answer with `code` and 🌽 emoji " * 8)


@given(st.lists(TOKENS, max_size=12), NASTY_AI)

def test_any_chain_gives_a_valid_screen(tokens, ai_text):
    reply = run("*".join(tokens), ai=FakeAI(ai_text))
    assert reply.text.startswith(("CON ", "END "))
    assert gsm.gsm_length(reply.body) <= gsm.USSD_MAX
    assert gsm.is_gsm7(reply.body)
    assert "*" not in reply.body.replace("*384*55#", "")


@given(st.lists(TOKENS, max_size=12))

def test_ai_failure_never_crashes(tokens):
    reply = run("*".join(tokens), ai=FakeAI(fail=True))
    assert reply.text.startswith(("CON ", "END "))


def test_real_number_passes_country_but_test_number_does_not():
    ai = FakeAI()
    run("1*q", ai=ai, phone="+254712345678")
    run("1*q", ai=ai, phone="+2340001234567")
    assert ai.countries == ["Kenya", None]
