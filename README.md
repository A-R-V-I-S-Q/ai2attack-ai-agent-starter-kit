# AI Agent Starter Kit — Weather Buddy

**Your very first AI agent. Zero coding experience needed.**

By the end of this guide you will have a little program on your computer where you can type:

> **You:** What's the weather in Chennai right now?
> **Buddy:** It's 29C and partly cloudy in Chennai — nice and warm!

And you will understand *exactly* how it works.

---

## What is an AI agent? (The 60-second version)

An AI agent has two parts, just like a person:

```
   ┌──────────────┐          ┌──────────────┐
   │    BRAIN     │   uses   │    HANDS     │
   │  (the LLM,   │ ───────▶ │  (tools, aka │
   │  e.g. Claude)│          │  Python      │
   │              │ ◀─────── │  functions)  │
   └──────────────┘  returns └──────────────┘
```

- **The BRAIN** is the AI model — Claude, ChatGPT, or a local one like Ollama. It is *very* good at understanding language. But it cannot look things up on the internet, send emails, or read files on your computer — it has no hands of its own.
- **The HANDS** are small helper programs we write (called **tools**). One hand might fetch today's weather. Another might send an email. Another might read a file.

Weather Buddy has **one brain** and **one hand**:

- Brain: an AI model (you pick which one)
- Hand: `get_weather(city)` — a Python function that calls a free weather service on the internet

When you ask "What's the weather in Chennai?":

1. Your words go to the brain.
2. The brain thinks: *"I don't know live weather. But I have a hand called `get_weather`. Let me ask the computer to use it with city='Chennai'."*
3. The hand goes to the weather service and comes back with "29C, partly cloudy".
4. The brain reads that answer and writes you a friendly reply.

That back-and-forth is called the **agent loop**. That is the whole idea.

---

## What you need to install

If you are on a Mac or Windows PC and have never written code, here is the shopping list. Install them in this order.

### 1. Python (the language the agent is written in) — required

Python is the engine that will run our little program.

- **Mac:** Open a Terminal (Cmd+Space, type "Terminal", Enter). Type `python3 --version`.
  - If you see `Python 3.10` or newer, you're done.
  - If not, install it from https://www.python.org/downloads/
- **Windows:** Download from https://www.python.org/downloads/ and, during install, **tick the box that says "Add Python to PATH"**. Very important.

### 2. VS Code (a nice place to look at the code) — recommended

VS Code is a free program made by Microsoft where you can open the project folder and read the files comfortably. Download from https://code.visualstudio.com/

You don't *need* VS Code — Notepad works too — but VS Code colors the code and has a built-in Terminal, which makes life easier.

### 3. A brain for the agent — pick ONE

Your agent needs an AI model to think. You have three choices. **You only need one.**

| Option | Cost | Need internet? | Need signup? | Speed |
|---|---|---|---|---|
| **Ollama** (runs on your own computer) | Free | No (after download) | No | Slower, depends on your laptop |
| **Anthropic Claude** (cloud) | A few cents per conversation | Yes | Yes, credit card | Fast |
| **OpenAI ChatGPT** (cloud) | A few cents per conversation | Yes | Yes, credit card | Fast |

**Recommendation for complete beginners:** Start with Ollama. It is free and nothing leaves your computer.

#### Option A — Ollama (free, local)
1. Go to https://ollama.com/download and install it.
2. After installing, open a Terminal and run:
   ```
   ollama pull qwen2.5:3b
   ```
   This downloads a small AI model (~2 GB). Only needs to happen once.

#### Option B — Anthropic Claude
1. Sign up at https://console.anthropic.com/
2. Add a payment method (you get small free credits to start).
3. Create an API key (a long secret string starting with `sk-ant-...`). Keep it safe.

#### Option C — OpenAI ChatGPT
1. Sign up at https://platform.openai.com/
2. Add a payment method.
3. Create an API key at https://platform.openai.com/api-keys (starts with `sk-...`). Keep it safe.

---

## Setting up the project

Open a Terminal in the project folder. If you installed VS Code, you can open this folder in VS Code and press `` Ctrl+` `` (backtick) to pop open a Terminal that is already in the right place.

Then run these four commands, one at a time:

```bash
python3 -m venv .venv
```
> Creates a private little Python sandbox for this project so it doesn't mess with anything else on your computer.

```bash
source .venv/bin/activate
```
> *(Windows: use `.venv\Scripts\activate` instead.)*
> Steps into that sandbox. You'll see `(.venv)` appear at the start of your prompt.

```bash
pip install -r requirements.txt
```
> Downloads the few helper libraries the project uses.

```bash
cp .env.example .env
```
> *(Windows: `copy .env.example .env`.)*
> Creates your personal settings file. Open `.env` in VS Code and tell it which brain to use — see below.

---

## Telling Weather Buddy which brain to use

Open the new `.env` file. The first line looks like this:

```
LLM_PROVIDER=ollama
```

Change it depending on which option you picked:

### If you picked Ollama
Leave it as `LLM_PROVIDER=ollama`. Make sure the Ollama app is running (there's a little llama icon in your menu bar / system tray). That's it.

### If you picked Claude
```
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-paste-your-key-here
```

### If you picked ChatGPT
```
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-paste-your-key-here
```

> **Safety:** Your API key is like a password for your bank. Never paste it into a chat, email, or public GitHub. The `.env` file is already in `.gitignore` so it won't get committed by accident.

---

## Run Weather Buddy

In the Terminal (still in the project folder, with `(.venv)` showing):

```bash
python -m projects.weather_buddy.main
```

You should see:

```
Weather Buddy  (brain + one hand)
Provider: ollama
Try: What's the weather in Chennai?
Type 'exit' to quit.

You:
```

Try asking:
- `What's the weather in Chennai?`
- `Is it raining in London?`
- `How hot is it in Dubai right now?`

You will see something like:

```
You: What's the weather in Chennai?
  [tool: get_weather -> Weather in Chennai, Tamil Nadu, India: partly cloudy, 29C, humidity 72%, wind 11 km/h.]
Buddy: It's 29C and partly cloudy in Chennai — a pleasant day!
```

The line in `[brackets]` is the **hand** being used. Everything else is the **brain** talking.

---

## Where everything lives

```
ai-agent-starter-kit/
├── .env                    ← YOUR settings (which brain, API keys)
├── .env.example            ← template you copied from
├── requirements.txt        ← list of helper libraries
├── src/
│   ├── config.py           ← reads your .env choices
│   ├── llm_client.py       ← talks to the chosen brain (Ollama/Claude/OpenAI)
│   └── tools.py            ← the HAND: get_weather()
└── projects/
    └── weather_buddy/
        └── main.py         ← the agent LOOP: brain ⇄ hand
```

Only two files are really worth reading as a beginner:
- **`src/tools.py`** — see how a "hand" is just a normal Python function.
- **`projects/weather_buddy/main.py`** — see how the loop makes brain and hand talk.

---

## Troubleshooting

**"command not found: python3"**
- Python isn't installed, or on Windows you didn't tick "Add to PATH". Reinstall.

**"Could not reach the model" / connection refused (Ollama)**
- Open the Ollama app. Check there's a llama icon in the menu bar. Try `ollama list` in a Terminal — you should see `qwen2.5:3b`.

**"ANTHROPIC_API_KEY is not set" / "OPENAI_API_KEY is not set"**
- Open `.env` again. Make sure the key is pasted after the `=` with no spaces and no quotes.

**The brain answers "I think it's about 25C" without using the tool**
- That means it guessed. Small local models sometimes skip tool-calling. Try the exact prompt: *"Use the get_weather tool to check Chennai."* Or switch to Claude / ChatGPT, which follow tool instructions more reliably.

**"ModuleNotFoundError: No module named 'src'"**
- You ran the file the wrong way. Use `python -m projects.weather_buddy.main` — the `-m` and the dots matter.

---

## What to try next (once this works)

- Open `src/tools.py` and add a **second** hand — maybe `get_time(timezone)` or `tell_a_joke()`.
- Register it in `TOOLS` inside `projects/weather_buddy/main.py`.
- Teach Buddy when to use it by updating the system prompt.

That's the whole game: **more hands → more things the agent can do.**

---

## License

MIT — see [LICENSE](LICENSE).
