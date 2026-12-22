# Vayort

A chatbot for **SDG 5: Gender Equality**. It helps students and the public understand gender
identities, LGBT rights and same-sex marriage laws. It is not legal or medical advice.

## First setup

Use Python 3.11 or 3.12. Open a terminal in the folder with main.py.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Open http://127.0.0.1:8000/. Fill in agent/prompt.py and add your own Gemini key
to the included .env file, then restart to enable model responses. The page displays a setup message
until those fields are configured.

On macOS or Linux, create the environment with python3, use .venv/bin/python
for installation and startup. The ZIP includes a blank .env file.

## Where to build

- agent/prompt.py defines the purpose, scope, guardrails, and tool instructions.
- knowledge/ holds your source material.
- tools/retrieval.py is the place to implement your retrieval.
- tools/registry.py registers tool descriptions, validated inputs, and functions.
- agent/controller.py obtains model decisions and supplies recent context.
- agent/workflow.py runs the graph and bounds its decisions.
- agent/memory.py keeps recent history in the running process.
- main.py connects browser messages to the workflow.
- web/ contains the page, styling, and message handling.

Follow the TODO comments. Implement the retrieval and tools required by your
project brief. The tool registry starts empty. Memory holds up to ten recent
messages per browser session and resets on server restart or session expiry.
New conversation clears that session's history.

## Sources (real documents, in knowledge/)

- IOM SOGIESC Glossary of Terms (May 2021)
- Gender Identity & LGBTQ+ Law Knowledge Base (current to December 15, 2026)
- qa_dataset.jsonl, 62 questions and answers. TODO: state how it was made.
- Republic Act 11313 with implementing rules (Philippine Commission on Women, 2020)

To add a source, put a .pdf, .jsonl, .txt, .md or .csv file in knowledge/ and restart.

## Tools

search_knowledge (retrieval), define_term, lookup_country, list_marriage_countries.

## Known limitations

- Keyword search: it can miss synonyms and works best with English sources.
- No complete marriage table yet. Add a CSV with country, region, status, year columns.
- Laws change after the source dates. Scanned pages are not read.
- No rate limit on the public chat endpoint.
- Memory holds ten messages and resets when the server restarts.

TODO: test results and each partner's contributions.

## Deployment

Put main.py and requirements.txt at the GitHub repository root.
Create a Python web service on Render.

- Build command: pip install -r requirements.txt
- Start command: python -m uvicorn main:app --host 0.0.0.0 --port $PORT
- Set GEMINI_API_KEY in Render's environment variables.
- Set GEMINI_MODEL there if you select a different model.

Keep .env out of GitHub. Test model access, quota, and your completed features
before the demonstration.

<!-- TODO: Add your GitHub and deployed app links. -->

The ZIP includes .env with an empty API key. Keep your filled-in .env private.
Git ignores .env. If you download your project from GitHub later, create .env
locally with GEMINI_API_KEY and GEMINI_MODEL before running it.
