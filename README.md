# AI Research Agent

Type a topic. One AI agent searches the web and writes a report with sources.

Built with [CrewAI](https://docs.crewai.com), Google Gemini, DuckDuckGo search and [Streamlit](https://streamlit.io).

## Files

```
AI-Research-Agent/
├── app.py                        The web page
├── research_agent.py             The AI agent, search tool and model list
├── pdf_export.py                 Makes the PDF download
├── requirements.txt              Libraries to install
├── README.md                     This guide
├── .gitignore                    Files that must not go to GitHub
└── .streamlit/
    ├── config.toml               Colors and fonts
    └── secrets.toml.example      Shows how to write your key file
```

## Get a free Gemini key

1. Open [Google AI Studio](https://aistudio.google.com/apikey) and sign in.
2. Create an API key and copy it.

Keep the key private. Never put it in the code or on GitHub.

## Run on your computer (Windows)

You need Python 3.11, 3.12 or 3.13. CrewAI does not support Python 3.14 yet.

Open PowerShell in the project folder and run these lines one by one:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
notepad .streamlit\secrets.toml
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Paste your key when Notepad opens, save the file, then run the last line.

## Put it online

1. Upload the project to GitHub. Do not upload `secrets.toml` or `.venv`.
2. Open [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **Create app** and choose your repository and branch.
4. Set the main file path to `app.py`.
5. Open **Advanced settings** and choose Python **3.12**.
6. In **Secrets**, paste this line with your real key:

   ```toml
   GEMINI_API_KEY = "paste-your-key-here"
   ```

7. Click **Save**, then **Deploy**. The first start takes a few minutes.

## How the free limits work

The app starts with `gemini-helium`. If that model is over its limit, it tries the next one in the `MODELS` list in `research_agent.py`.

Limits belong to your Google project, so all visitors share them. More keys from the same project do not give more free use. If every model is full, the app asks the visitor to try later.

On the free plan, Google may use the text you send to improve its products. Do not research private information.
