# SciSpace R&D Intelligence App

**Which battery studies should your team read first?** Build a research assistant with Python, Streamlit and the SciSpace API. In the recorded example, 100 search results become 43 recent papers. Of the ten papers mentioning pouch cells, just one reports cycle count, lithium thickness and confirmed cycling at 5 MPa or less for that format.

**Research your own topic** with [app/streamlit_app.py](app/streamlit_app.py) or **follow the video** with [replay/streamlit_app.py](replay/streamlit_app.py). [Deployment instructions](#deploy-the-dashboard)

![The R&D Intelligence Hub opens the Morning Brief, compares pouch-cell evidence and explores a question about durability.](docs/hub-walkthrough.gif)

## Get your API key

1. [Sign up for the SciSpace API](https://platform.scispace.com/?via=apidataprofessor) or sign in. New accounts get $5 in free credits.
2. Open the [SciSpace dashboard](https://platform.scispace.com/dashboard) and select your project.
3. Go to **API Keys** and select **New API key**.
4. Give the key a name, such as `streamlit-research-app`, choose an expiration date, and create the key.
5. Copy the key and save it in a password manager. When you [run the live app](#run-your-own-research), set it as the `SCISPACE_API_KEY` environment variable.

For screenshots, see the [SciSpace API key guide](https://platform.scispace.com/docs/api-keys).

## Choose your starting point

| I want to… | Start here | What happens |
| --- | --- | --- |
| Investigate my own question | [SciSpace API app](#run-your-own-research) | Search current papers and generate a report with your [API key](https://platform.scispace.com/?via=apidataprofessor) |
| Reproduce the video | [Replay](#quickstart) | Explore the saved report, evidence table and gap map |
| Learn the workflow | [Practice (optional)](#optional-practice-without-a-key) | Edit a prompt and simulate a Task using saved papers |

## Quickstart

Install [Python 3.12](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads). You need internet access for the initial setup. No SciSpace account is needed for Replay or Practice.

Open a terminal or PowerShell in the folder where you want to keep the project. Clone the repository and enter the project folder.

```sh
git clone https://github.com/dataprofessor/scispace.git
cd scispace
```

Continue in the same terminal with the commands for your operating system.

**macOS or Linux**

```sh
cd replay
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python replay.py
python -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

**Windows PowerShell**

```powershell
cd replay
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe replay.py
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

Look for **Eligible: 43**, **Experimental: 29** and **All three measures: 1** in the terminal. Open the local URL Streamlit prints. Keep the terminal running. Select **180 days** in Research settings, then open **Knowledge Gap Finder → Pouch → All three** to see the paper behind that count.

## Deploy the dashboard

Use Python 3.12 and select the main file for the experience you want.

| Experience | Main file path | Setup |
| --- | --- | --- |
| Research your own topic | [app/streamlit_app.py](app/streamlit_app.py) | Set `SCISPACE_API_KEY` in deployment secrets. Restrict access to people authorized to use your credits. |
| Explore the four tutorial tabs | [replay/streamlit_app.py](replay/streamlit_app.py) | Uses the included recordings. No key required. |

Each folder includes its own `requirements.txt`.

**Following the video?** The original command `python -m streamlit run app.py` inside `replay/` still opens the same [dashboard](replay/dashboard.py). The terminal script `python replay.py` checks the numbers.

## Optional: Practice without a key

Press Ctrl+C to stop Streamlit. Stay in `replay/` and run the following in your activated environment.

```sh
python -m streamlit run practice.py --server.address 127.0.0.1
```

On Windows, replace `python` with `.\.venv\Scripts\python.exe`.

Choose **Practice Search**, set the number of papers to two, edit your question and inspect the resulting prompt. **Practice Task** and **Check status** simulate submission and completion. No new scientific answer is generated.

## Run your own research

Use the Search API to find papers on your topic, then ask the Task API to compare the evidence. Set `SCISPACE_API_KEY` to [your project key](#get-your-api-key) in the terminal that will launch Streamlit. Keep the key out of your code.

If you followed the quickstart, stop Streamlit with Ctrl+C and run `cd ..` from `replay/` to return to the repository root. In your activated Python 3.12 environment, run

```sh
python -m pip install -r app/requirements.txt
python -m streamlit run app/streamlit_app.py --server.address 127.0.0.1
```

Choose **Run Search**, review the papers and edit your question. Select **Run Task** to generate the report. Search and Task use credits separately. Save the Task ID and use **Check status** to follow the same job. Download the output before refreshing. Live results vary. The interactive gap map uses curated checks specific to the replay.

## How it works

```mermaid
flowchart TB
    R[Replay] -->|Read saved evidence| F[(Local recordings)]
    F -->|Match papers to CSV rows| M[Morning Brief and gap map]
    F -->|Load saved papers| P[Practice]
    P -->|Build a prompt locally| S[Simulated Task]
    L[Live] -->|Send topic and filters| A[SciSpace Search API]
    A -->|Return ranked records| D["select_papers()"]
    D -->|Filter dates and deduplicate| B["task_body()"]
    B -->|Submit approved prompt| T[SciSpace Task API]
    T -->|Check status and retrieve files| O[Report and attachments]
    classDef ui fill:#ffe1e7,stroke:#e0245e,color:#30202b
    classDef api fill:#e4e5ff,stroke:#6656bd,color:#25204d
    classDef py fill:#cfefea,stroke:#178074,color:#163834
    classDef file fill:#fde9c9,stroke:#c77d1a,color:#462d0b
    class R,P,L,M ui
    class A,T api
    class B,D,S py
    class F,O file
```

## Where to start reading the code

| File | What to look for |
| --- | --- |
| [replay/replay.py](replay/replay.py) | Reproduce the numbers without launching a browser. |
| [app/streamlit_app.py](app/streamlit_app.py) | Launch your own SciSpace research workflow. |
| [app/research_form.py](app/research_form.py) | Follow the search form, prompt preview and report downloads. |
| [replay/streamlit_app.py](replay/streamlit_app.py) | Launch the recorded tutorial dashboard. |
| [replay/dashboard.py](replay/dashboard.py) | The four tabs and their shared controls. |
| [replay/app.py](replay/app.py) | Shortcut for the command shown in the video. |
| [replay/evidence_views.py](replay/evidence_views.py) and [gap_map.py](replay/gap_map.py) | Trace pressure labels and format-specific coverage to the CSV. |
| [replay/practice.py](replay/practice.py) | See how a simulated client reuses the live form. |
| [app/scispace_api.py](app/scispace_api.py) | Reuse the Python functions below in your own application. |
| [tests/](tests/) | Check the three modes without API calls. |

### Python client

| Function | Endpoint | Input → result |
| --- | --- | --- |
| `search(topic, days)` | `POST /search` | Topic and date window → ranked records, filtered papers and request metadata |
| `select_papers(records, start, end)` | Local | Raw records and inclusive dates → unique papers in rank order |
| `task_body(question, papers)` | Local | Question and selected sources → bounded prompt |
| `submit(body)` | `POST /tasks` | Approved prompt → Task ID |
| `status(task_id)` | `GET /tasks/{id}` | Task ID → status and available output |
| `download(file_id)` | `GET /files/{id}/content` | Attachment ID → file bytes |

## Example cost

The December 13, 2026 replay uses one saved Search. The 180-day Task reused those results.

| Operation | Example cost (USD) |
| --- | ---: |
| Fresh Search, 100 ranked records | $0.015 estimated |
| Python date filtering, 43 selected papers | $0 |
| One Task, brief and evidence CSV | $0.958 recorded, rounded |
| Local gap map and replay | $0 |
| **Estimated total with a fresh Search** | **$0.973** |

Task costs vary. Check the [SciSpace dashboard](https://platform.scispace.com/dashboard) before spending credits. See the [API documentation](https://platform.scispace.com/docs), [Task examples](https://platform.scispace.com/docs/tasks/examples) and [agent setup](https://platform.scispace.com/docs/agents).

## Tests and troubleshooting

Run `python -m unittest discover -s tests -v` from the repository root with the replay environment active. On Windows use `.\replay\.venv\Scripts\python.exe` in place of `python`. The tests simulate API responses.

If Streamlit can’t find your key, restart it from the terminal where you set `SCISPACE_API_KEY`. If the port is busy, append `--server.port 8502` to the launch command.

## License and data

The [MIT license](LICENSE) covers original software and associated documentation. The recordings, generated reports, research data, third-party materials and walkthrough media are excluded. See [data provenance and reuse](docs/DATA.md).
