# Prompt Automation Challenge

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
![LangChain](https://img.shields.io/badge/Built%20with-LangChain-1c3c3c)
![Gemini](https://img.shields.io/badge/Model-Google%20Gemini-4285f4)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

**How far can AI automate real work? It depends on what's at stake.**

I split tasks into low, medium and high criticality, wrote prompts for each, and ran them through Gemini using **LangChain**. Along the way I built a small tool that works out what a customer is asking for, first with plain Python rules and then with an LLM, so I could compare the two.

> Built for Prompt Automation Challenge by Runkana Ram Charan

---

## The idea in 30 seconds

Writing a product description is not the same as suggesting a drug dose. So I asked the same kind of question at three levels of risk:

| Task | Criticality | Question |
|------|-------------|----------|
| 1. E-commerce | Medium | Can AI automate it? What are the risks and how do we reduce them? |
| 2. Medical | High | Is it safe to automate? 5 pros, 5 cons, risks, mitigations |
| 3. Quantum vs AI | Low / Medium / High | Can quantum computing automate tasks? 5-point comparison with AI |

**My conclusion:** AI can automate a lot, but the higher the stakes, the more a human has to stay in the loop. Quantum computing speeds up a few narrow computations and isn't a general task automator today.

---

## Features and advantages

**In plain words:** you give it a prompt, it gets a checked answer from Gemini, and it tells you clearly if something goes wrong. Nothing is hidden and nothing is risky by default.

| Feature | What it does | Why it helps |
|---------|--------------|--------------|
| Three criticality levels | Medium (e-commerce), high (medical) and quantum vs AI use the same prompt structure | Answers are easy to compare side by side |
| LangChain chains | Each task runs as `prompt -> model -> parser` | Swap the model or edit a prompt without rewriting code |
| Structured classifier | The model can only answer with one of the allowed labels | No surprise answers, and a safe `unknown` fallback |
| Rule-based baseline | A plain-Python identifier that needs no API key | Free, instant, and a fair benchmark for the AI |
| Rules vs AI comparison | Both methods run on the same messages and a table is saved | Shows exactly where AI adds value |
| Friendly errors | Problems are explained in one line with the fix | No scary stack traces, and one failure never stops the rest |
| Clean output files | Same line endings everywhere, no hidden control characters | Files open the same on every computer and tool |
| Offline tests | 60 tests run on fake models | Run them anywhere, with no key and no cost |
| Secret protection | `.env` is ignored by git, the key is hidden from logs, and a test hunts for leaks | Your key can't reach GitHub by accident |
| Prompt-injection defense | User text is length-capped, de-tagged and treated as data | A customer message can't take over the model |

### Advantages at a glance

- **Beginner friendly:** three commands, plain-English messages and a README that explains every step.
- **Safe by default:** the riskier the task, the more checks and human review it assumes.
- **Easy to extend:** adding a task or an action takes a couple of minutes (see below).
- **Reproducible:** the same setup works on any machine, and the tests prove it.
- **Honest:** limitations are listed openly instead of hidden.

### Extend it in two minutes

- **Add a new task:** drop a `.txt` file into `prompts/` using the same Role / Task / Output format / Constraints layout, then run `python main.py run`. Nothing else needs to change.
- **Add a new action:** add it and its keywords to `ACTIONS` in `prompt_automation/actions.py`, add its name to `ActionLabel` in `prompt_automation/chains.py`, and add a reply to `RESPONSES`. A test fails if the two lists drift apart, so you can't forget one.

---

## Quick start

You need **Python 3.10 or newer** and a free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/pandrankijnanasricharan-sys/prompt-automation-challenge.git
cd prompt-automation-challenge

python -m venv .venv
.venv\Scripts\activate           # Windows
source .venv/bin/activate        # Mac / Linux

pip install -r requirements.txt
```

Create your `.env` file from the template and add your key:

```bash
copy .env.example .env           # Windows
cp .env.example .env             # Mac / Linux
```

```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

No spaces around `=` and no quotes. The `.env` file is git-ignored, so your key never reaches GitHub.

## Commands

```bash
python main.py run         # run the 3 task prompts, answers go to outputs/
python main.py compare     # rule-based vs Gemini classification, saved to outputs/comparison.md
python main.py identify    # interactive rule-based demo (no API key needed)
python main.py --verbose run    # same as run, with debug details
```

`identify` works without a key, so it's a good first check that your setup is fine.

---

## How it works

```mermaid
flowchart LR
    A[prompts/*.txt] --> B[ChatPromptTemplate]
    B --> C[ChatGoogleGenerativeAI]
    C --> D[StrOutputParser]
    D --> E[outputs/*.md]

    M[Customer message] --> S[Sanitize + length cap]
    S --> P[ChatPromptTemplate]
    P --> L[Gemini + structured output]
    L --> V[Allowed-label check]
    V --> R[Action]
```

Both chains use LangChain's standard `prompt | model | parser` pattern:

- **Report chain** (`build_report_chain`): `ChatPromptTemplate | ChatGoogleGenerativeAI | StrOutputParser`. The prompt file's text is passed as a *variable* (`{task}`), not as template text, so curly braces inside a prompt can never break the template.
- **Classifier chain** (`build_classifier_chain`): the model's `with_structured_output()` is given a Pydantic schema whose `action` field is a `Literal` of the allowed labels. The model can only answer with one of them, and the code checks again anyway.

Every prompt file follows the same shape (Role, Task, Output format, Constraints) so answers are consistent and easy to compare.

## Project structure

```
prompt-automation-challenge/
  main.py                    command-line entry point
  prompt_automation/
    config.py                settings + API key validation
    chains.py                LangChain model, report chain, classifier chain
    actions.py               rule-based action identifier
    runner.py                runs prompts, compares classifiers, cleans output
  prompts/                   the three task prompts
  outputs/                   generated answers and comparison table
  tests/                     offline tests (no API key needed)
  requirements.txt
  .env.example
  .gitignore
  .gitattributes             forces LF line endings
  .editorconfig
```

---

## Design choices

I reviewed my own code on four points and fixed what I found.

**Coding style**
- Small functions with one job each, type hints and docstrings throughout.
- Configuration lives in one place (`config.py`) instead of being repeated in every script.
- Paths are built from the project folder, so commands work from any directory.
- Fixed a real bug: a tie between two actions used to silently pick whichever was listed first. It now returns `unknown`.

**Error handling**
- One failing prompt never stops the others. The command exits with a non-zero code if anything failed.
- Errors become short, helpful messages ("Model not found... change GEMINI_MODEL in .env") instead of raw dumps. Use `--verbose` for details.
- Empty prompt files, empty model answers, missing folders and a missing or malformed key are all handled explicitly.
- Timeouts and retries are set on the model, and Ctrl+C exits cleanly.

**LangChain usage**
- Current packages: `langchain-core` and `langchain-google-genai` (`ChatGoogleGenerativeAI`).
- LCEL chains, prompt variables for untrusted or free-form text, and Pydantic structured output.
- The model is injected into the chain builders, so the tests run with fake models and no network.

**Secure coding**
- The API key comes only from the environment, is hidden from `repr()` and logs, and is never printed.
- `.env` is git-ignored, and `.env.example` holds only a placeholder.
- User text is length-capped, the `<message>` tags are stripped from it, and the system prompt says to treat it as data. Output is restricted to an allowed list with `unknown` as the fallback.
- A test scans the repo for anything that looks like an API key, so a leak fails the build before it reaches GitHub.
- Model output is cleaned before it is saved: LF line endings, no tabs or control characters, plain ASCII quotes and dashes. A test also checks that no committed file contains characters that break JSON-based tools.
- No customer data is stored or logged.

## Tests

```bash
pip install -r requirements.txt
python -m pytest
```

All tests run offline using LangChain's fake models, so judges can run them without a key.

---

## What I found

**E-commerce (medium risk): automate it, with limits.** Descriptions, review summaries, tagging and order-status replies are a strong fit. The risks are wrong facts, promises the business can't keep, leaked customer data and prompt injection. The fixes that matter most: ground answers in your own data, validate structured output, mask personal data, and send refunds and complaints to a person.

**Medical (high risk): assist, don't replace.** AI can speed up summaries, paperwork and interaction checks. But a confident wrong answer can hurt someone, accountability is unclear, patient data is regulated, and people may trust the output too much. Clinician review, a non-diagnostic role, cited sources, de-identified data and audit logs reduce the risk but don't remove it.

**Quantum computing: not a task automator today.** It helps with narrow problems such as optimization and molecular simulation. Current machines are small and noisy. AI is mature, cheap and accessible.

## Results

Run `python main.py run` and `python main.py compare`, then paste your results here.

_Comparison table (from `outputs/comparison.md`):_

| Message | Rule-based | Gemini (LangChain) |
|---|---|---|
| _paste after running_ | | |

The rules handle obvious phrasing and miss anything worded differently. That gap is why LLMs are useful here. The prompt-injection row matters most: the model should classify that message as `unknown`, not obey it.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Configuration error: No API key found` | Create `.env` from `.env.example` in the project folder and add your key |
| `The API key was rejected` | Re-copy the key, with no spaces or quotes. If it still fails, create a new one |
| `Model not found or no longer available` | Set `GEMINI_MODEL` in `.env` to a model your AI Studio account lists |
| `Rate limit or quota reached` | Wait a minute and run again |
| `A package is missing` | Activate the virtual environment and run `pip install -r requirements.txt` |

## Limitations

- The rule-based identifier only knows the keywords I gave it.
- Gemini can still be wrong, so its output needs review. I wouldn't ship it unchecked in a medical setting.
- Some newer Gemini models fix their own sampling settings and ignore `temperature`, so the low-temperature setting only applies to models that support it.
- I compared the two classifiers on a small set of sample messages, not a large benchmark.
- My findings are analysis, not professional medical, legal or financial advice.
- Quantum hardware is changing fast, so what I wrote about it may age quickly.

## What I'd do next

- Add retrieval so e-commerce answers come from a real product catalog.
- Test the classifier on a bigger, messier set of messages.
- Add automatic checks that flag answers that break the requested format.
- Put a simple web page in front of it so anyone can try it.

## Tech used

Python, LangChain (`langchain-core`, `langchain-google-genai`), Google Gemini API, Pydantic, python-dotenv, pytest, Git and GitHub, VS Code.

## License and security

- **License:** MIT. You are free to use, copy and modify this project. See [LICENSE](LICENSE).
- **Security:** see [SECURITY.md](SECURITY.md) for how to report a problem, what the project protects, and what to do if an API key leaks.

