import os
from threading import Lock
from tavily import TavilyClient

mutex = Lock()
tavily_client = None

def get_tavily_client () -> TavilyClient:
    global tavily_client
    if not tavily_client:
        with mutex:
            if not tavily_client:
                tavily_client = TavilyClient(os.getenv('TAVILY_API_KEY'))
    return tavily_client

def search (query : str) -> list:
    client = get_tavily_client()
    response = client.search(query=query , max_results=5)
    return response.get("results", [])

def extract (url : str) -> list:
    client = get_tavily_client()
    response = client.extract(urls=[url])
    results = response.get("results" , [])
    if results : 
        return results[0].get("raw_content" , "")
    return ""