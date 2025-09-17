from litellm import completion
import os
from dotenv import load_dotenv
import requests
import json

MODEL_CONFIG = {
    "openai/gpt-4o-mini": {
        "api_key_env": "OPENAI_API_KEY",
        "provider": "openai"
    },
    "openai/gpt-3.5-turbo": {
        "api_key_env": "OPENAI_API_KEY",
        "provider": "openai"
    },
    "deepseek/deepseek-chat": {
        "api_key_env": "DEEPSEEK_API_KEY",
        "provider": "deepseek"
    },
    "gemini/gemini-2.0-flash": { 
        "api_key_env": "GEMINI_API_KEY",
        "provider": "gemini"
    }
}

SERPER_API_URL = "https://google.serper.dev/search"

def search_with_serper(query, snippet_limit=3):
    load_dotenv()
    
    SERPER_API_KEY = os.getenv("SERPER_API_KEY")
    
    if not SERPER_API_KEY:
        raise ValueError("Serper API key is missing. Set SERPER_API_KEY in environment variables.")
    
    headers = {"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"}
    payload = json.dumps({"q": query, "num": 5}) 
    
    response = requests.post(SERPER_API_URL, headers=headers, data=payload)
    if response.status_code != 200:
        print(f"Error: Failed to fetch search results for '{query}'.")
        return ""
    
    search_data = response.json()
    snippets = [result["snippet"] for result in search_data.get("organic", []) if "snippet" in result][:snippet_limit]
    
    return " ".join(snippets)

def rank_facts_by_falsehood(facts, model):
    
    response = completion(
        model=model,
        messages=[
            {"role": "system", "content": "You are an AI that ranks statements by their likelihood of being false or misleading."},
            {"role": "user", "content": f"Please select from the following facts the five most likely to be false:{chr(10).join(facts)}"}
        ],
        max_tokens=500
    )
    
    if "choices" in response and response["choices"]:
        ranked_facts = response["choices"][0]["message"]["content"].split("\n")
    return ranked_facts

def check_facts_in_article(article_text: str, model: str):
    load_dotenv()
    
    """
    Uses AI to fact check the article based on google search results.
    
    Parameters:
      topic (str): The prompt to use.
      model (str): The model to use.
      max_tokens: Optional int; if None, defaults to 1000.
    Returns:
      text - a fact checked article.
    """
    
    if model not in MODEL_CONFIG:
        raise ValueError(f"Unsupported model: {model}. Choose from {list(MODEL_CONFIG.keys())}")
    
    api_key_env = MODEL_CONFIG[model]["api_key_env"]
    api_key = os.getenv(api_key_env)
    
    if not api_key:
        raise ValueError(f"API key for {model} is missing. Set {api_key_env} in environment variables.")
    
    try:
        
        response = completion(
            model=model,
            messages=[
                {"role": "system", "content": "Extract distinct factual statements from the given article, one per line."},
                {"role": "user", "content": f"Extract facts from this article:{article_text}"}
            ],
            max_tokens=1500
        )
        
        if "choices" not in response or not response["choices"]:
            print("Error: No facts extracted.")
            return article_text
        
        extracted_facts = [fact.strip() for fact in response["choices"][0]["message"]["content"].split("\n") if fact.strip()]
        
        if not extracted_facts:
            print("Warning: No facts found in the article.")
            return article_text
    except Exception as e:
        print(f"Error during fact extraction: {e}")
        return article_text
    
    ranked_facts = rank_facts_by_falsehood(extracted_facts, model)
    
    fact_analysis = {}
    
    for fact in ranked_facts:
        print(f"Fact: {fact}")
        if not fact.strip(): 
            print("Skipping empty fact.")
            continue
    
        search_results = search_with_serper(fact)
    
        if not search_results:  
            print(f"Warning: No search results for fact: {fact}")
            fact_analysis[fact] = "No relevant information found."
            continue

        verification_result = completion(
            model=model,
            messages=[
                {"role": "system", "content": "You are an AI fact-checker. Compare the given fact with search results and provide corrections or confirmations."},
                {"role": "user", "content": f"Fact: {fact}Search Results: {search_results}What is your analysis?"}
            ],
            max_tokens=500
        )
    
        if "choices" in verification_result and verification_result["choices"]:
            fact_analysis[fact] = verification_result["choices"][0]["message"]["content"]
        else:
            fact_analysis[fact] = "No clear verification found."

    
    if not fact_analysis:
        print("No fact insights generated.")
        return article_text
    
    try:
        fact_analysis_str = "\n".join([f"- {fact}: {analysis}" for fact, analysis in fact_analysis.items()])
        corrected_article_response = completion(
            model=model,
            messages=[
                {"role": "system", "content": "Revise the article based on fact-checking insights while maintaining tone and style."},
                {"role": "user", "content": f"Here is the article:{article_text}Here are the fact-checking insights :{fact_analysis_str} Please update the article accordingly."}

            ],
            max_tokens=2000
        )
        
        return corrected_article_response["choices"][0]["message"]["content"]
    
    except Exception as e:
        print(f"Error during article correction: {e}")
        return article_text 