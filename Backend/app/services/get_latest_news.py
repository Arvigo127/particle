import requests
from config import Config
from newspaper import Article

def get_latest_news(topic: str):
    
    api_key = Config.NEWS_API_KEY
    if not api_key:
        return "api key failed"
        
    topic_encoded = topic.replace(" ", "%20")
    news_url = f"https://newsapi.org/v2/everything?q={topic_encoded}&language=en&apiKey={api_key}"
    response = requests.get(news_url)
    data = response.json()

    
    if data.get("status") != "ok":
        return "Failed to fetch news."
    
    num_articles = 3
    articles = data.get("articles", [])[:num_articles]

    
    # Start fallback index right after the initial articles
    fallback_index = num_articles  
    
    for idx, article in enumerate(articles):
        got_full_text = False
        while not got_full_text and fallback_index < len(data.get("articles", [])):
            article_url = article['url']
            article_response = requests.get(article_url)
            if article_response.status_code == 200:
                art = Article(article_url)
                art.download()
                art.parse()
                # Check if the article text is complete (i.e., not truncated)
                if "[+" not in art.text and "chars]" not in art.text:
                    articles[idx]['content'] = art.text
                    got_full_text = True
                else:
                    # Fallback to next available article from NewsAPI
                    article = data.get("articles")[fallback_index]
                    articles[idx] = article
                    fallback_index += 1
            else:
                # Fallback to next available article if fetch fails
                print('fallback because status: ' + str(article_response.status_code))
                article = data.get("articles")[fallback_index]
                articles[idx] = article
                fallback_index += 1

    headlines = [
        f"{a['title']} - {a['source']['name']} - Published on: {a['publishedAt']}: {a.get('content', 'No content')}"
        for a in articles
    ]
    return headlines
