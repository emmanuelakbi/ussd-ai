import asyncio
import json

import httpx
import pytest

from app.ai import AIClient, AIUnavailable


def gemini_reply(text: str) -> dict:
    return {"candidates": [{"content": {"parts": [{"text": text}]}}]}


def client_with(handler, timeout=6.5) -> AIClient:
    return AIClient(api_key="test-key", timeout=timeout, transport=httpx.MockTransport(handler))


async def test_calls_gemini_with_prompt_and_key():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["key"] = request.headers["x-goog-api-key"]
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json=gemini_reply("Plants need nitrogen."))

    ai = client_with(handler)
    ans = await ai.answer("short", "2", "pcm", True, ("Why my maize yellow",), "Ghana")
    assert ans.text == "Plants need nitrogen." and ans.source == "gemini"
    assert "gemini-3.5-flash-lite:generateContent" in seen["url"]
    assert seen["key"] == "test-key"
    system = seen["body"]["systemInstruction"]["parts"][0]["text"]
    assert "Pidgin" in system and "100 characters" in system and "farmers" in system
    assert "The user is in Ghana" in system


async def test_second_identical_question_comes_from_cache():
    calls = []

    def handler(request):
        calls.append(1)
        return httpx.Response(200, json=gemini_reply("Answer."))

    ai = client_with(handler)
    await ai.answer("short", "1", "en", False, ("q",))
    again = await ai.answer("short", "1", "en", False, ("q",))
    assert again.source == "cache" and len(calls) == 1


async def test_http_error_raises_unavailable():
    ai = client_with(lambda r: httpx.Response(429, json={"error": "quota"}))
    with pytest.raises(AIUnavailable):
        await ai.answer("short", "1", "en", False, ("q",))


async def test_timeout_raises_unavailable():
    async def slow(request):
        await asyncio.sleep(1)
        return httpx.Response(200, json=gemini_reply("late"))

    ai = client_with(slow, timeout=0.05)
    with pytest.raises(AIUnavailable):
        await ai.answer("short", "1", "en", False, ("q",))


async def test_empty_or_malformed_reply_raises_unavailable():
    for payload in ({"candidates": []}, gemini_reply("   "), {"nope": 1}):
        ai = client_with(lambda r, p=payload: httpx.Response(200, json=p))
        with pytest.raises(AIUnavailable):
            await ai.answer("short", "1", "en", False, ("q",))


async def test_thought_parts_are_skipped():
    payload = {"candidates": [{"content": {"parts": [{"text": "thinking...", "thought": True}, {"text": "Final."}]}}]}
    ai = client_with(lambda r: httpx.Response(200, json=payload))
    assert (await ai.answer("short", "1", "en", False, ("q",))).text == "Final."


def test_farming_prompt_rules_out_deadly_fumigants():
    from app.prompts import system_prompt

    prompt = system_prompt("short", "2", "ha", True)
    assert "Phostoxin" in prompt and "Sniper" in prompt and "PICS" in prompt


async def test_demo_mode_without_key():
    ans = await AIClient(api_key=None).answer("short", "1", "en", False, ("What is osmosis",))
    assert ans.source == "demo" and "What is osmosis" in ans.text


def test_country_from_phone():
    from app.prompts import country_from_phone

    assert country_from_phone("+2348031234567") == "Nigeria"
    assert country_from_phone("+254712345678") == "Kenya"
    assert country_from_phone("+27821234567") == "South Africa"
    assert country_from_phone("+15551234567") is None


def test_unknown_country_gets_africa_wide_advice():
    from app.prompts import system_prompt

    assert "across Africa" in system_prompt("short", "4", "en", False, None)


def two_provider_client(gemini, groq, hedge=0.05, timeout=2.0) -> AIClient:
    async def handler(request):
        if "groq.com" in str(request.url):
            return await groq(request)
        return await gemini(request)

    return AIClient(api_key="g", groq_key="q", hedge_after=hedge, timeout=timeout,
                    transport=httpx.MockTransport(handler))


def groq_reply(text: str) -> dict:
    return {"choices": [{"message": {"content": text}}]}


async def test_groq_takes_over_when_gemini_is_slow():
    async def slow_gemini(request):
        await asyncio.sleep(1)
        return httpx.Response(200, json=gemini_reply("late"))

    async def fast_groq(request):
        body = json.loads(request.content)
        assert body["messages"][0]["role"] == "system" and "Pidgin" in body["messages"][0]["content"]
        return httpx.Response(200, json=groq_reply("From Groq."))

    ans = await two_provider_client(slow_gemini, fast_groq).answer("short", "2", "pcm", True, ("q",))
    assert (ans.text, ans.source) == ("From Groq.", "groq")


async def test_fast_gemini_does_not_call_groq():
    calls = []

    async def gemini(request):
        return httpx.Response(200, json=gemini_reply("From Gemini."))

    async def groq(request):
        calls.append(1)
        return httpx.Response(200, json=groq_reply("x"))

    ans = await two_provider_client(gemini, groq, hedge=0.5).answer("short", "1", "en", False, ("q",))
    assert ans.source == "gemini" and calls == []


async def test_groq_used_when_gemini_errors():
    async def broken(request):
        return httpx.Response(503, json={"error": "busy"})

    async def groq(request):
        return httpx.Response(200, json=groq_reply("Backup answer."))

    ans = await two_provider_client(broken, groq, hedge=5).answer("short", "1", "en", False, ("q",))
    assert ans.source == "groq"


async def test_both_down_raises_unavailable():
    async def broken(request):
        return httpx.Response(503, json={"error": "busy"})

    with pytest.raises(AIUnavailable):
        await two_provider_client(broken, broken).answer("short", "1", "en", False, ("q",))
