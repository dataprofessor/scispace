# SciSpace R&D Intelligence App walkthrough

Use [app/streamlit_app.py](app/streamlit_app.py) to [research your own topic](#4-run-your-own-question) with SciSpace. To follow the battery tutorial, run [replay/streamlit_app.py](replay/streamlit_app.py). The video’s original `replay/app.py` shortcut also works. [About the replay data](docs/DATA.md)

## 1. Start with saved data

Install [Git](https://git-scm.com/downloads) and [Python 3.12](https://www.python.org/downloads/). The initial setup needs internet access. Replay uses the included files and requires no SciSpace account, key or credits.

Open a terminal or PowerShell and run these commands once. If you already cloned the project, start in the `scispace` folder and skip this block.

```sh
git clone https://github.com/dataprofessor/scispace.git
cd scispace
```

On macOS or Linux, run

```sh
cd replay
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python replay.py
python -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

On Windows, open PowerShell and run

```powershell
cd replay
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe replay.py
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

Open the local URL printed by Streamlit, normally http://127.0.0.1:8501/. Your terminal must keep running. Press Ctrl+C there to stop. If the records are missing, check that `replay/recordings/` is present in your clone and that you ran the commands from `replay/`.

## 2. Reproduce the checkpoints

- Select Morning Brief and the 180-day saved result. The 100 ranked records span a broader window. Python keeps 43 from June 17 through December 13, inclusive. Longer windows can use saved search results without a new analysis.
- Compare the saved Search request with `replay.py`. The payload is the request body. Saved examples omit abstracts and use placeholder Task and file IDs. The app only needs authentication headers when calling a live endpoint.
- In Browse Research Papers, select Original Search. Compare Older (56), Undated (1) and Recent (43).
- In API Inputs & Outputs, inspect Task prompt. The live app constructs its prompt in [task_body](app/scispace_api.py). The saved Task already finished. The original attachments and the edited Morning Brief serve different purposes.
- In Study Evidence, select Experimental. The CSV has 43 rows and 11 columns. After removing 14 reviews, three of the 29 experimental papers meet the pressure screen using the app’s curated labels.
- In Examine Study Evidence, look up the Electron delocalization study. Check [An et al., Methods](https://doi.org/10.1038/s41467-026-77650-6). Search for “interfacial contact”. What does that sentence tell you about pressure during cycling?
- In Knowledge Gap Finder, compare the pouch row’s pressure and All three cells. Ten papers mention pouch cells. Three satisfy the pressure screen and only one also reports cycle count and lithium thickness for that format. Papers may mention more than one format. A gap describes the available sample.

## 3. Practice without spending credits

Stop the replay with Ctrl+C. Stay inside `replay/` with your virtual environment active. Run `python -m streamlit run practice.py --server.address 127.0.0.1`. In PowerShell use `.\.venv\Scripts\python.exe -m streamlit run practice.py --server.address 127.0.0.1`.

1. Confirm the **Practice · Offline** label. The topic is fixed to the recorded battery search. No key is needed.
2. Choose 180 days, then **Practice Search**. Expect 43 papers. Compare with 90 days.
3. Return to 180 days and run Practice Search again. Set the paper count to two. Edit the question and expand the prompt. Can you locate both paper IDs?
4. Select **Practice Task** and **Check status**. The simulation confirms completion. No new scientific answer is generated. Use the replay for the real saved report.

## 4. Run your own question

Stop practice with Ctrl+C. From `replay/`, run `cd ..` to return to the repository root. The replay environment already includes the live dependencies. Create a project key in your SciSpace dashboard. Enter it only at the hidden prompt. Never paste it into a script or commit it.

**macOS (zsh)**

```sh
read -rs 'SCISPACE_API_KEY?SciSpace key: '
export SCISPACE_API_KEY
python -m streamlit run app/streamlit_app.py --server.address 127.0.0.1
```

**Linux (Bash)**

```sh
read -rs -p 'SciSpace key: ' SCISPACE_API_KEY
export SCISPACE_API_KEY
python -m streamlit run app/streamlit_app.py --server.address 127.0.0.1
```

**Windows PowerShell 7**

```powershell
$env:SCISPACE_API_KEY = Read-Host "SciSpace key" -MaskInput
.\replay\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py --server.address 127.0.0.1
```

Opening the app makes no API calls. In **Live** mode, **Run Search** and **Run Task** are separately billed. Check current pricing first. Review the returned records, edit the question to match your topic, select how many papers to send, then inspect the prompt. Save the Task ID. Use **Check status** to follow that same Task. Download the files before closing or refreshing the tab. Close the terminal when done.

Live results depend on today's date, indexing and selected sources. The live app initially selects up to five papers. The curated battery map belongs to the replay.

## Troubleshooting

| Symptom | Try this |
| --- | --- |
| Repository unavailable | Sign in with a GitHub account that has access. |
| Missing Streamlit or pandas | Activate the replay environment and run `python -m pip install -r requirements.txt` from replay. |
| Missing recordings | Check that the full checkout includes `replay/recordings/`. Run `python replay.py` inside replay. |
| Missing key | Set it in the terminal that launches Streamlit, then restart the app. |
| Interrupted request | Check the dashboard for the existing job before submitting anything again. |
| Port in use | Stop the previous app or append `--server.port 8502` to the launch command. |

To check both modes offline, run `python -m unittest discover -s tests` from the repository root in the activated environment. On Windows use `.\replay\.venv\Scripts\python.exe -m unittest discover -s tests`. Tests use simulated network responses.
