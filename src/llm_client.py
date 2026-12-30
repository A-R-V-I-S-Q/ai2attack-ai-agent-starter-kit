"""
Unified LLM client. Call chat(messages, tools=None) and it will talk to
whichever backend is selected by LLM_PROVIDER in the .env file:

  - "ollama"    (local, free)
  - "anthropic" (Claude, cloud, paid)
  - "openai"    (ChatGPT, cloud, paid)

The returned value always looks like an Ollama-style message:
  {
    "role": "assistant",
    "content": "<text>",
    "tool_calls": [                          # optional
      {"function": {"name": "...", "arguments": {...}}, "id": "..."}
    ]
  }
That way the rest of the starter kit can stay the same regardless of provider.
"""

import json
import requests
from . import config


# --------------------------------------------------------------------------
# Public entry point
# --------------------------------------------------------------------------
def chat(messages, tools=None):
    provider = config.LLM_PROVIDER
    if provider == "ollama":
        return _chat_ollama(messages, tools)
    if provider == "anthropic":
        return _chat_anthropic(messages, tools)
    if provider == "openai":
        return _chat_openai(messages, tools)
    if provider == "scripted":
        return _chat_scripted(messages, tools)
    raise ValueError(
        f"Unknown LLM_PROVIDER '{provider}'. Use ollama, anthropic, openai, or scripted."
    )


# --------------------------------------------------------------------------
# Scripted "brain" — a tiny rule-based stand-in so demos run with no LLM.
# It understands ONE intent: "what's the weather in <city>?" and emits the
# same tool_call shape a real model would, then composes a friendly reply
# after the tool returns. Good enough for a rehearsed demo; it will say
# "I only know how to check the weather" for anything else.
# --------------------------------------------------------------------------
import re as _re
import uuid as _uuid


_CITY_PATTERNS = [
    _re.compile(r"\bweather (?:in|for|at) ([A-Za-z][A-Za-z .'\-]+?)(?:[\?\.!,]|$)", _re.I),
    _re.compile(r"\b(?:in|at|for) ([A-Za-z][A-Za-z .'\-]+?)(?:[\?\.!,]|$)", _re.I),
    _re.compile(r"\b([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)\b"),  # last-ditch: a capitalized word
]


def _extract_city(text):
    text = (text or "").strip()
    for pat in _CITY_PATTERNS:
        m = pat.search(text)
        if m:
            city = m.group(1).strip().rstrip("?.! ,")
            # Filter false positives from the loose last pattern
            if city.lower() in {"i", "you", "it", "the", "weather", "umbrella", "what", "whats"}:
                continue
            return city
    return None


def _chat_scripted(messages, tools):
    # Find the last message that matters.
    last = messages[-1] if messages else {}
    role = last.get("role")

    # Case 1: we just got a tool result -> summarize it in one friendly sentence.
    if role == "tool":
        result = str(last.get("content", ""))
        # Pull temperature + description out of our known tool output format.
        summary = _friendly_summary(result)
        return {"role": "assistant", "content": summary}

    # Case 2: a user message -> decide whether to call the tool.
    if role == "user":
        text = last.get("content", "") or ""
        looks_weathery = any(
            w in text.lower() for w in ("weather", "temperature", "umbrella", "rain", "hot", "cold")
        )
        city = _extract_city(text) if looks_weathery else None
        if city:
            return {
                "role": "assistant",
                "content": "",
                "tool_calls": [{
                    "id": f"call_{_uuid.uuid4().hex[:8]}",
                    "function": {"name": "get_weather", "arguments": {"city": city}},
                }],
            }
        # Fallback — no city detected / off-topic question.
        return {
            "role": "assistant",
            "content": (
                "I'm the scripted demo brain — I only know how to check the weather. "
                "Try: \"What's the weather in Chennai?\""
            ),
        }

    # Case 3: anything else (shouldn't happen in the normal loop).
    return {"role": "assistant", "content": "(scripted brain: nothing to say)"}


def _friendly_summary(tool_result):
    # The real get_weather returns strings like:
    # "Weather in Chennai, Tamil Nadu, India: partly cloudy, 29.0C, humidity 68%, wind 13.6 km/h."
    m = _re.match(
        r"Weather in ([^:]+):\s*([^,]+),\s*([\d.]+)C,\s*humidity\s*(\d+)%,\s*wind\s*([\d.]+)\s*km/h",
        tool_result or "",
    )
    if not m:
        return tool_result or "I couldn't get the weather right now."
    place, desc, temp, hum, wind = m.groups()
    temp_f = float(temp)
    umbrella = any(w in desc.lower() for w in ("rain", "drizzle", "shower", "thunder"))
    hint = " You might want an umbrella!" if umbrella else ""
    warmth = "warm" if temp_f >= 28 else ("mild" if temp_f >= 18 else "cool")
    return f"It's {desc} and a {warmth} {temp}°C in {place.split(',')[0]} right now.{hint}"


# --------------------------------------------------------------------------
# Ollama
# --------------------------------------------------------------------------
def _chat_ollama(messages, tools):
    payload = {
        "model": config.OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
    }
    if tools:
        payload["tools"] = tools

    response = requests.post(
        f"{config.OLLAMA_HOST}/api/chat",
        json=payload,
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["message"]


# --------------------------------------------------------------------------
# Anthropic Claude
# --------------------------------------------------------------------------
def _chat_anthropic(messages, tools):
    if not config.ANTHROPIC_API_KEY:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Add it to your .env file."
        )
    try:
        import anthropic
    except ImportError as exc:
        raise RuntimeError(
            "The 'anthropic' package is not installed. Run: pip install -r requirements.txt"
        ) from exc

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    # Claude takes the system prompt as a separate argument.
    system_text = ""
    claude_messages = []
    for m in messages:
        role = m.get("role")
        if role == "system":
            system_text = (system_text + "\n" + (m.get("content") or "")).strip()
            continue
        if role == "tool":
            # A prior tool result — reply back as a user turn containing tool_result.
            claude_messages.append({
                "role": "user",
                "content": [{
                    "type": "tool_result",
                    "tool_use_id": m.get("tool_use_id") or m.get("name", "tool"),
                    "content": str(m.get("content", "")),
                }],
            })
            continue
        if role == "assistant" and m.get("tool_calls"):
            # Replay a prior assistant tool-call turn.
            blocks = []
            if m.get("content"):
                blocks.append({"type": "text", "text": m["content"]})
            for call in m["tool_calls"]:
                fn = call.get("function", {})
                args = fn.get("arguments", {})
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except Exception:
                        args = {"_raw": args}
                blocks.append({
                    "type": "tool_use",
                    "id": call.get("id") or f"tool_{fn.get('name')}",
                    "name": fn.get("name"),
                    "input": args,
                })
            claude_messages.append({"role": "assistant", "content": blocks})
            continue
        claude_messages.append({
            "role": role,
            "content": m.get("content", ""),
        })

    kwargs = {
        "model": config.ANTHROPIC_MODEL,
        "max_tokens": 1024,
        "messages": claude_messages,
    }
    if system_text:
        kwargs["system"] = system_text
    if tools:
        kwargs["tools"] = [_openai_tool_to_anthropic(t) for t in tools]

    resp = client.messages.create(**kwargs)

    text_parts = []
    tool_calls = []
    for block in resp.content:
        btype = getattr(block, "type", None)
        if btype == "text":
            text_parts.append(block.text)
        elif btype == "tool_use":
            tool_calls.append({
                "id": block.id,
                "function": {
                    "name": block.name,
                    "arguments": block.input or {},
                },
            })

    message = {"role": "assistant", "content": "".join(text_parts)}
    if tool_calls:
        message["tool_calls"] = tool_calls
    return message


def _openai_tool_to_anthropic(tool):
    """Turn an Ollama/OpenAI-style tool schema into Anthropic's shape."""
    fn = tool.get("function", {})
    return {
        "name": fn.get("name"),
        "description": fn.get("description", ""),
        "input_schema": fn.get("parameters", {"type": "object", "properties": {}}),
    }


# --------------------------------------------------------------------------
# OpenAI ChatGPT
# --------------------------------------------------------------------------
def _chat_openai(messages, tools):
    if not config.OPENAI_API_KEY:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Add it to your .env file."
        )
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError(
            "The 'openai' package is not installed. Run: pip install -r requirements.txt"
        ) from exc

    client = OpenAI(api_key=config.OPENAI_API_KEY)

    oai_messages = []
    for m in messages:
        role = m.get("role")
        if role == "tool":
            oai_messages.append({
                "role": "tool",
                "tool_call_id": m.get("tool_call_id") or m.get("name", "tool"),
                "content": str(m.get("content", "")),
            })
            continue
        if role == "assistant" and m.get("tool_calls"):
            oai_calls = []
            for call in m["tool_calls"]:
                fn = call.get("function", {})
                args = fn.get("arguments", {})
                if not isinstance(args, str):
                    args = json.dumps(args)
                oai_calls.append({
                    "id": call.get("id") or f"call_{fn.get('name')}",
                    "type": "function",
                    "function": {"name": fn.get("name"), "arguments": args},
                })
            oai_messages.append({
                "role": "assistant",
                "content": m.get("content") or "",
                "tool_calls": oai_calls,
            })
            continue
        oai_messages.append({"role": role, "content": m.get("content", "")})

    kwargs = {"model": config.OPENAI_MODEL, "messages": oai_messages}
    if tools:
        kwargs["tools"] = tools

    resp = client.chat.completions.create(**kwargs)
    choice = resp.choices[0].message

    message = {"role": "assistant", "content": choice.content or ""}
    if choice.tool_calls:
        calls = []
        for c in choice.tool_calls:
            args = c.function.arguments or "{}"
            try:
                args = json.loads(args)
            except Exception:
                args = {"_raw": args}
            calls.append({
                "id": c.id,
                "function": {"name": c.function.name, "arguments": args},
            })
        message["tool_calls"] = calls
    return message
