import os
from flask import Flask, render_template, request
import requests

app = Flask(__name__)

_summarizer = None
def get_summarizer():
    global _summarizer
    if _summarizer is None:
        from transformers import pipeline
        _summarizer = pipeline("summarization", model=os.getenv("SUMMARIZER_MODEL", "facebook/bart-large-cnn"))
    return _summarizer

# Apify configuration comes from environment variables; never commit tokens.
APIFY_DATASET_ID = os.getenv("APIFY_DATASET_ID", "")
APIFY_TOKEN = os.getenv("APIFY_TOKEN", "")
API_URL = f"https://api.apify.com/v2/datasets/{APIFY_DATASET_ID}/items?token={APIFY_TOKEN}" if APIFY_DATASET_ID and APIFY_TOKEN else ""

def fetch_news(api_url):
    response = requests.get(api_url)
    if response.status_code == 200:
        try:
            data = response.json()
            return data
        except ValueError:
            return []
    return []

def summarize_text(text):
    if len(text) > 1024:
        text = text[:1024]
    elif len(text) == 0:
        return "No summary available."

    try:
        summary = get_summarizer()(text, max_length=250, min_length=100, do_sample=False)
        return summary[0]['summary_text']
    except Exception as e:
        print(f"Error summarizing text: {e}")
        return "Summary generation failed due to an error."

@app.route('/')
def index():
    page = int(request.args.get('page', 1))
    articles = fetch_news(API_URL)
    articles_data = []

    if articles:
        start = (page - 1) * 5
        end = start + 5
        for article in articles[start:end]:
            url = article.get('url', 'No URL')
            title = article.get('title', 'No Title')
            date = article.get('date', 'No Date')
            authors = article.get('author', [])
            author_names = ', '.join([author.split('/')[-1] for author in authors]) if authors else 'No Author'
            image_url = article.get('image', 'No Image')
            text = article.get('text', '')
            summary = summarize_text(text)

            articles_data.append({
                'url': url,
                'title': title,
                'date': date,
                'author': author_names,
                'image': image_url,
                'summary': summary,
                'full_text': text  # Send the full text for the detailed view
            })

    return render_template('index.html', articles=articles_data, page=page)

@app.route('/article/<int:id>')
def article(id):
    articles = fetch_news(API_URL)
    article = articles[id]
    return render_template('article.html', article=article)

if __name__ == "__main__":
    if os.getenv("NGROK_AUTH_TOKEN"):
        from pyngrok import ngrok
        ngrok.set_auth_token(os.environ["NGROK_AUTH_TOKEN"])
        print("ngrok tunnel:", ngrok.connect(5000).public_url)
    app.run(host="127.0.0.1", port=5000)
