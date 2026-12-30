# Tool calling: what happens?

In Weather Buddy:

1. Python sends the conversation and the `get_weather` tool description to the brain (Ollama / Claude / OpenAI).
2. The brain may return a `tool_calls` request — for example: call `get_weather` with `city="Chennai"`.
3. Python checks the requested tool name against its allowlist.
4. Python runs the Python function `get_weather("Chennai")`, which calls the Open-Meteo API.
5. Python sends the result back to the brain as a tool message.
6. The brain reads the result and produces a friendly final reply.

Important: a tool call is a *request* from the model, not permission to execute arbitrary code. Your application must enforce an allowlist, validate the arguments, and apply authorization checks before running anything.
