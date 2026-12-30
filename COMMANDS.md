# Commands to Run Weather Buddy

Every command you need, in order. Copy-paste them into your Terminal one at a time.

> **Where to open Terminal:** On Mac press `Cmd + Space`, type "Terminal", hit Enter. On Windows search "PowerShell" in the Start menu. In VS Code, press `` Ctrl + ` `` (backtick) to open a Terminal inside the editor.

---

## 0. Check what you already have

Run these first just to confirm your computer is ready. If any say "command not found", install that tool before moving on.

```bash
python3 --version
```
> Should print `Python 3.10.x` or higher.

```bash
pip3 --version
```
> Should print a pip version.

```bash
git --version
```
> Optional — only needed if you're cloning this project from GitHub.

---

## 1. Go into the project folder

```bash
cd /Users/I578057/Downloads/ai-agent-starter-kit
```

> On your own machine, change the path to wherever you saved the folder.

---

## 2. Create a Python sandbox (virtual environment)

This keeps the project's libraries separate from the rest of your system.

```bash
python3 -m venv .venv
```

Activate it:

**Mac / Linux:**
```bash
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

> After activation your prompt shows `(.venv)` at the start — that means you're inside the sandbox. You'll need to run `source .venv/bin/activate` again every time you open a new Terminal.

---

## 3. Install the Python libraries

```bash
pip install -r requirements.txt
```

> Installs `requests`, `python-dotenv`, `anthropic`, and `openai`. Takes about 30 seconds.

---

## 4. Create your settings file

**Mac / Linux:**
```bash
cp .env.example .env
```

**Windows:**
```powershell
copy .env.example .env
```

Then open `.env` in VS Code (or any text editor):

```bash
code .env
```

> Change the `LLM_PROVIDER` line to whichever brain you want. See the three options below.

---

## 5. Choose ONE brain

### Option A — Ollama (free, local, recommended for beginners)

**5A.1 — Make sure Ollama is installed**
```bash
ollama --version
```
> If not installed, download from https://ollama.com/download

**5A.2 — Start the Ollama service**
```bash
ollama serve
```
> Keep this Terminal window open. Open a NEW Terminal window for the rest of the steps. OR just open the Ollama desktop app — the llama icon in your menu bar / system tray means it's running.

**5A.3 — Download the AI model (one-time, ~2 GB)**
```bash
ollama pull qwen2.5:3b
```

**5A.4 — Confirm the model is there**
```bash
ollama list
```
> You should see `qwen2.5:3b` in the list.

**5A.5 — In your `.env` file, make sure it says:**
```
LLM_PROVIDER=ollama
```

---

### Option B — Anthropic Claude (cloud, paid)

**5B.1 — Get an API key**
- Go to https://console.anthropic.com/
- Sign up, add a payment method
- Create an API key (starts with `sk-ant-...`)

**5B.2 — Paste it into your `.env` file:**
```
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-paste-your-key-here
```

> No commands to run — just edit the file.

---

### Option C — OpenAI ChatGPT (cloud, paid)

**5C.1 — Get an API key**
- Go to https://platform.openai.com/api-keys
- Sign up, add a payment method
- Create a key (starts with `sk-...`)

**5C.2 — Paste it into your `.env` file:**
```
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-paste-your-key-here
```

---

## 6. Run Weather Buddy

Make sure you are:
- In the project folder (`cd /Users/I578057/Downloads/ai-agent-starter-kit`)
- Inside the Python sandbox (you see `(.venv)` in your prompt)
- If using Ollama: the Ollama app or `ollama serve` is running

Then:

```bash
python -m projects.weather_buddy.main
```

> **Important:** use `python -m projects.weather_buddy.main` (with `-m` and dots), NOT `python projects/weather_buddy/main.py`.

You should see:

```
Weather Buddy  (brain + one hand)
Provider: ollama
Try: What's the weather in Chennai?
Type 'exit' to quit.

You:
```

Now type a question:

```
You: What's the weather in Chennai?
```

And watch the brain call the hand and reply.

Type `exit` to quit.

---

## 7. When you come back tomorrow

You don't need to redo everything. Just:

```bash
cd /Users/I578057/Downloads/ai-agent-starter-kit
source .venv/bin/activate
python -m projects.weather_buddy.main
```

> On Windows the activation line is `.venv\Scripts\Activate.ps1` instead.

Three commands. That's it.

---

## Common problems — one-line fixes

| What you see | Fix |
|---|---|
| `command not found: python3` | Install Python from https://python.org/downloads (on Windows, tick "Add to PATH") |
| `command not found: ollama` | Install from https://ollama.com/download |
| `Could not reach the model` (Ollama) | Open the Ollama app, or run `ollama serve` in another Terminal |
| `ANTHROPIC_API_KEY is not set` | Open `.env`, paste your key after `=` with no quotes and no spaces |
| `OPENAI_API_KEY is not set` | Same as above, for `OPENAI_API_KEY` |
| `ModuleNotFoundError: No module named 'src'` | You ran it wrong. Use `python -m projects.weather_buddy.main` |
| `ModuleNotFoundError: No module named 'anthropic'` (or `openai`) | You forgot step 3. Run `pip install -r requirements.txt` |
| No `(.venv)` in your prompt | You forgot to activate. Run `source .venv/bin/activate` |
| The agent answers without calling the tool | Small local models sometimes skip tool-calling. Try: *"Use the get_weather tool to check the weather in Chennai."* Or switch to Claude / ChatGPT. |

---

## Switching brains later

You don't have to reinstall anything. Just open `.env`, change the `LLM_PROVIDER=` line to `ollama`, `anthropic`, or `openai`, save, and re-run step 6.
