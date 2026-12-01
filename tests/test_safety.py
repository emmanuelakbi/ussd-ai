import pytest

from app.safety import is_emergency


@pytest.mark.parametrize(
    "text",
    [
        "My baby is NOT breathing",
        "my mama don faint for market",
        "Ejo bu omo mi",
        "maciji ya sare shi",
        "obara anaghi akwusi",
        "he drank poison",
        "Chest pain and sweating",
    ],
)
def test_emergency_detected(text):
    assert is_emergency(text)


@pytest.mark.parametrize(
    "text",
    [
        "What is osmosis",
        "Why do my gums bleed when I brush",
        "best fertiliser for maize",
        "yaya zan gyara suma ta",  # Hausa: how do I fix my hair ("suma" = hair)
    ],
)
def test_normal_questions_are_not_emergencies(text):
    assert not is_emergency(text)
