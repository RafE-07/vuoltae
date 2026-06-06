import os
import requests
import google.generativeai as genai
from django.conf import settings
from .models import NewsItem, WeirdKnowledge, MotivationalQuote

genai.configure(api_key=settings.GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')

def fetch_news():
    """Fetch EN and BN news, then let AI curate top 10."""
    headlines = []
    for lang in ['en', 'bn']:
        url = f"https://gnews.io/api/v4/top-headlines?lang={lang}&max=10&apikey={settings.GNEWS_API_KEY}"
        resp = requests.get(url).json()
        for art in resp.get('articles', []):
            headlines.append({
                'title': art['title'],
                'description': art.get('description', ''),
                'lang': lang,
            })

    # Build prompt for Gemini
    prompt = (
        "You are an AI curator for a dashboard called VUOLTAE. "
        "From the following news articles (mix of English and Bangla), "
        "select the 10 most important breaking worldwide stories. "
        "For each, write a one-sentence 'derivation' that explains why it matters, "
        "in the same language as the original title. "
        "Return the result as a JSON list: [{'title':..., 'derivation':..., 'lang':'en'/'bn'}, ...]\n\n"
    )
    for i, h in enumerate(headlines):
        prompt += f"{i+1}. [{h['lang']}] {h['title']} – {h['description']}\n"

    try:
        response = model.generate_content(prompt)
        # Gemini's response might contain markdown, we parse the JSON manually
        raw = response.text
        # Find the JSON array
        start = raw.find('[')
        end = raw.rfind(']') + 1
        curated = eval(raw[start:end])   # safe for our own generated content
    except Exception:
        # Fallback: use the raw headlines
        curated = [{'title': h['title'], 'derivation': h['description'][:200], 'lang': h['lang']}
                   for h in headlines[:10]]

    # Clear old news and store new
    NewsItem.objects.all().delete()
    for item in curated:
        NewsItem.objects.create(
            title=item['title'],
            derivation=item['derivation'],
            language=item['lang']
        )

def generate_weird_knowledge():
    prompt = (
        "Generate 5 weird, mind-blowing facts from nature, space, and science. "
        "Each fact should be a single paragraph of 2-3 sentences in English. "
        "Return as JSON list of strings."
    )
    try:
        resp = model.generate_content(prompt)
        raw = resp.text
        start = raw.find('[')
        end = raw.rfind(']') + 1
        facts = eval(raw[start:end])
    except Exception:
        facts = ["The universe is weird."] * 5

    WeirdKnowledge.objects.all().delete()
    for f in facts:
        WeirdKnowledge.objects.create(fact=f)

def generate_motivational_quotes():
    prompt = (
        "Give 5 short, powerful motivational quotes from famous authors or their books. "
        "2 in Bengali, 3 in English. Return as JSON list of objects: "
        "[{'quote': '...', 'author': '...', 'lang': 'en'/'bn'}, ...]"
    )
    try:
        resp = model.generate_content(prompt)
        raw = resp.text
        start = raw.find('[')
        end = raw.rfind(']') + 1
        quotes = eval(raw[start:end])
    except Exception:
        quotes = [{'quote': 'Stay hungry, stay foolish.', 'author': 'Steve Jobs', 'lang': 'en'}] * 5

    MotivationalQuote.objects.all().delete()
    for q in quotes:
        MotivationalQuote.objects.create(
            quote=q['quote'],
            author=q['author'],
            language=q['lang']
        )

def refresh_all_content():
    fetch_news()
    generate_weird_knowledge()
    generate_motivational_quotes()