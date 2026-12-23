# AI Study Planner Agent

A study assistant that plans your week, keeps track of tasks and answers questions from your lecture notes. Built with LangChain for AIM414 Autonomous Intelligent Systems.

## You need

- Python 3.11 or 3.12
- A free Groq API key from https://console.groq.com/keys
- Internet on the first run (the embedding model downloads once, and the LLM is hosted)

## Run it

Windows:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env

macOS / Linux:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env

Open `.env`, paste your key, then:

    streamlit run app.py

The MCP server starts automatically. To score tool selection run `python evaluate.py`.

## Try

- "I have 2 hours a day. My AI exam is 2027-01-15 and needs 12 hours. Plan it from 2027-01-02."
- "What is MCP? Show your source."
- "Add a task to revise RAG by 2027-01-10" then press Approve in the sidebar.

## Architecture

```mermaid
flowchart LR
    U[Student] --> UI[Streamlit] --> A[LangChain agent]
    A --> L[LLM]
    A --> T[Local tools]
    T --> DB[(SQLite)]
    T --> V[(ChromaDB)]
    D[Lecture files] --> V
    A -- MCP stdio --> S[MCP server: planning tools]
```

## Lifecycle

Goal intake (chat input), planning (LLM), tool selection, action, observation, memory update (checkpointer per session), then repeat or answer. It stops when the model has no more tool calls or after 8 model calls. Each answer has a "How I got there" panel.

## Tools

| Tool | Where | Job |
|---|---|---|
| make_study_plan | MCP | Day by day plan, earliest deadline first, 2 hour blocks |
| calculate_study_time | MCP | Available days and hours |
| search_lectures | local | RAG search with sources |
| list_tasks | local | Read tasks |
| add_task, complete_task, delete_task | local | Queued until the student approves |

## RAG choices

- Chunk size 800 characters with 120 overlap: about one full idea per chunk without cutting sentences apart often.
- Embeddings all-MiniLM-L6-v2: small, free and fine on a laptop CPU. It works best with English.
- k = 4: enough context without flooding the prompt.

The notes in `data/` are short samples. Replace or extend them with lecture files you are allowed to use.

## Limitations

- Chat memory is lost when the page is reloaded. Tasks are kept.
- Scanned PDFs have no text and are skipped.
- The planner does not know how hard a topic is; the hours come from the student.
- The model can still pick the wrong tool or misread a chunk, so check the sources.
- One user only, with no login.

## Team

- Ahmed Mohamed Ahmed Abdulaziz, 23013441
- Ahmed Ayman Shaker Helal, 23018538
- Mohamed Abdulmagid Elbatal, 23014408

## AI assistance

An AI assistant (Claude) was used to write the code, sample notes and documentation.
