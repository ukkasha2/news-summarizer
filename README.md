# News Summarizer

Flask app by Ukasha Aminu Aliyu that fetches news articles from an Apify dataset and summarises article text with a Hugging Face summarization pipeline.

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env  # fill values locally; never commit .env
export APIFY_DATASET_ID=... APIFY_TOKEN=...
python app.py
```
Optional: set `NGROK_AUTH_TOKEN` to expose a local tunnel, and `SUMMARIZER_MODEL` to choose the model.

## Security note
Earlier versions contained hardcoded API/tunnel tokens. Those tokens must be revoked/rotated in Apify and ngrok dashboards, and git history must be rewritten or the repository recreated before it is treated as clean. Current code reads all secrets from environment variables.
