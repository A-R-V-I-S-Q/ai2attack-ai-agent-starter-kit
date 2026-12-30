"""
Weather Buddy — your first AI agent.

An AI agent = BRAIN + HANDS.

  BRAIN (the LLM)   : understands what you said and decides what to do next.
                      It does NOT know today's weather.
  HANDS (the tools) : small Python functions the brain is allowed to call
                      to actually get things done in the real world.
                      Here, one hand: get_weather(city).

This file is the "loop" that lets the brain and the hand talk to each other.
"""

from src.llm_client import chat
from src.config import LLM_PROVIDER
from src.tools import get_weather


# -------------------------------------------------------------------------
# 1. Describe the HAND to the brain, so the brain knows the tool exists,
#    what it does, and what input it needs.
# -------------------------------------------------------------------------
TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Look up the current weather for a city anywhere in the world.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The city to look up, e.g. 'Chennai' or 'Tokyo'."
                }
            },
            "required": ["city"]
        }
    }
}]


# -------------------------------------------------------------------------
# 2. Instructions for the brain — its personality and when to use its hand.
# -------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are Weather Buddy, a friendly weather assistant. "
    "When the user asks about weather, temperature, or whether to carry an umbrella, "
    "you MUST call the get_weather tool to look up real data — never make it up. "
    "After the tool returns, explain the result in one short, friendly sentence."
)


def run_one_tool_call(call):
    """Actually run the function the brain asked for."""
    name = call["function"]["name"]
    args = call["function"].get("arguments", {}) or {}

    if name == "get_weather":
        city = str(args.get("city", ""))
        return get_weather(city)
    return f"Sorry, I don't have a tool called '{name}'."


def main():
    print("Weather Buddy  (brain + one hand)")
    print(f"Provider: {LLM_PROVIDER}")
    print("Try: What's the weather in Chennai?")
    print("Type 'exit' to quit.\n")

    # The brain remembers the whole conversation in this list.
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        user_text = input("You: ").strip()
        if user_text.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not user_text:
            continue

        messages.append({"role": "user", "content": user_text})

        try:
            # The brain and hand may need to go back-and-forth a few times.
            # We cap it at 4 turns so it can never loop forever.
            for _ in range(4):
                reply = chat(messages, tools=TOOLS)
                messages.append(reply)

                tool_calls = reply.get("tool_calls") or []

                # No tool was requested -> the brain is done talking.
                if not tool_calls:
                    print(f"Buddy: {reply.get('content', '')}\n")
                    break

                # The brain asked us to use a hand. Run each call, feed results back.
                for call in tool_calls:
                    result = run_one_tool_call(call)
                    print(f"  [tool: {call['function']['name']} -> {result}]")
                    messages.append({
                        "role": "tool",
                        "name": call["function"]["name"],
                        "tool_call_id": call.get("id", ""),
                        "tool_use_id": call.get("id", ""),
                        "content": result,
                    })
            else:
                print("Stopped after too many tool calls. Try a simpler question.\n")

        except Exception as exc:
            print(f"Something went wrong: {exc}")
            print("Check your .env file and that your provider is reachable.\n")


if __name__ == "__main__":
    main()
