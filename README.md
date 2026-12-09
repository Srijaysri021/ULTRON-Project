# ULTRON Document Research

Index PDF, TXT, and Markdown documents in Qdrant, then ask questions and inspect the passages behind each answer.
## 🎬 ULTRON – 3D Project Demo

<p align="center">
  <img src="./ULTRON%20-demo.gif" width="100%" alt="ULTRON 3D Demo"/>
</p>

---
## Run locally

From this folder in PowerShell, use Python 3.12 or later.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Fill in `.env`, then run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

| Setting | Value |
| --- | --- |
| `QDRANT_URL` | Your Qdrant cluster HTTPS URL |
| `QDRANT_API_KEY` | A key with read and write access to the collection, and create access for first-time indexing |
| `COLLECTION_NAME` | Defaults to `jarvis-streamlit`. Use an existing collection name to search previously indexed documents |
| `GOOGLE_API_KEY` | Your Gemini API key. Required for chat |
| `GEMINI_MODEL` | Gemini model available to your API key |

## Deploy on Streamlit Community Cloud

1. Commit and push this folder's Git repository to GitHub.
2. In Streamlit Community Cloud, select **Create app** and choose the repository, the `main` branch, and `app.py` as the entrypoint.
3. In **Advanced settings**, choose Python 3.12 and add the following under **Secrets** with your own values.

```toml
QDRANT_URL = "https://your-cluster.qdrant.io"
QDRANT_API_KEY = "your-qdrant-key"
COLLECTION_NAME = "jarvis-streamlit"
GOOGLE_API_KEY = "your-gemini-key"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```

4. Click **Deploy**. See the [Streamlit Community Cloud deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

## Using the workspace

- Open **Index documents**, choose your files, and click **Index in Qdrant**. Files are limited to 20 MB and 500,000 extracted characters each. Scanned PDFs need OCR first.
- Uploads create the collection on first use. An existing collection must use the same `BAAI/bge-small-en-v1.5` model, a 384-dimensional unnamed cosine vector, and `source` and `text` payload fields.
- Uploading the same file again upserts the same passages. Changed passages are added alongside earlier ones.
- Each question retrieves up to three passages independently. Gemini receives the question and those passages. Chat history lives in the browser session.
- Anyone who can open the app can index documents and ask questions against the shared collection.
