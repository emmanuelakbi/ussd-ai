from hypothesis import given
from hypothesis import strategies as st

from app import gsm

PRINTABLE_GSM = st.text(
    alphabet=st.sampled_from(sorted(c for c in gsm.GSM_BASIC if c not in "\r\x1b")), max_size=300
)


@given(st.text(max_size=400))
def test_to_gsm7_output_is_always_gsm7(text):
    assert gsm.is_gsm7(gsm.to_gsm7(text))


@given(st.text(alphabet=st.characters(min_codepoint=0x20, max_codepoint=0x7E), max_size=300))
def test_to_gsm7_keeps_plain_ascii(text):
    assert gsm.to_gsm7(text) == text.replace("`", "")


def test_to_gsm7_folds_west_african_letters():
    assert gsm.to_gsm7("Ẹ kú àárọ̀, ṣé dáadáa ni?") == "E ku aaro, se daadaa ni?"
    assert gsm.to_gsm7("ɗan ƙasa ƴaƴa") == "dan kasa yaya"
    assert gsm.to_gsm7("Ọ dị mma") == "O di mma"
    assert gsm.to_gsm7("₦5,000 – “cheap” 🌽") == "N5,000 - \"cheap\" "


@given(st.text(max_size=500), st.integers(min_value=0, max_value=500))
def test_fit_never_exceeds_limit(text, limit):
    assert gsm.gsm_length(gsm.fit(text, limit)) <= limit


@given(st.text(max_size=150))
def test_fit_leaves_short_text_alone(text):
    assert gsm.fit(text, 160) == text if gsm.gsm_length(text) <= 160 else True


def test_fit_prefers_sentence_end():
    text = "Osmosis is water moving through a membrane. It goes from weak to strong solution and keeps going."
    assert gsm.fit(text, 60) == "Osmosis is water moving through a membrane."


def test_fit_cuts_on_word_with_marker():
    out = gsm.fit("one two three four five six seven eight nine ten", 20)
    assert out.endswith("..") and gsm.gsm_length(out) <= 20 and " " in out


@given(st.text(max_size=900))

def test_split_sms_rejoins_and_respects_part_sizes(raw):
    text = gsm.to_gsm7(raw)
    parts = gsm.split_sms(text)
    assert "".join(parts) == text
    if len(parts) == 1:
        assert gsm.gsm_length(parts[0]) <= gsm.SMS_SINGLE
    else:
        assert all(gsm.gsm_length(p) <= gsm.SMS_PART for p in parts)


@given(st.text(max_size=2000))
def test_clean_ai_text_fits_three_sms(raw):
    text = gsm.clean_ai_text(raw, gsm.SMS_MAX)
    assert len(gsm.split_sms(text)) <= gsm.SMS_MAX_PARTS
    assert gsm.is_gsm7(text)


def test_strip_markdown():
    md = "## Answer\n**Osmosis** is _water_ moving.\n- point one\n* point two\n1. step `code` [link](http://x)"
    assert gsm.strip_markdown(md) == "Answer Osmosis is water moving. point one point two step code link"
    assert gsm.strip_markdown("use snake_case names") == "use snake_case names"


@given(st.text(max_size=300))
def test_strip_markdown_removes_markers(text):
    out = gsm.strip_markdown(text)
    assert "*" not in out and "#" not in out and "`" not in out and "\n" not in out
