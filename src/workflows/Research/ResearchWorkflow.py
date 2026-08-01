from langgraph.graph import START, END, StateGraph
from typing import TypedDict, Annotated
from pydantic import BaseModel
from src.workflows.Research.TavilyWebScrapper import search, extract

class Document(BaseModel):
    url: str
    title: str
    content: str
    score: float = 0.0

def reduce_docs(old_docs: list[Document], new_docs: list[Document]) -> list[Document]:
    merged = {doc.url: doc for doc in old_docs}
    for doc in new_docs:
        if doc.url in merged:
            existing = merged[doc.url]
            # Merge logic: update if score is higher, or if scores are equal and the new doc has content
            if doc.score > existing.score or (doc.score == existing.score and doc.content and not existing.content):
                merged[doc.url] = doc
        else:
            merged[doc.url] = doc
    return list(merged.values())

class ResearchState(TypedDict):
    original_query: str
    retrieved_documents: Annotated[list[Document], reduce_docs]

def search_articles_node(state: ResearchState) -> dict:
    raw_results = search(state["original_query"])
    new_docs = [
        Document(
            url=r.get("url", ""),
            title=r.get("title", ""),
            content="",
            score=r.get("score", 0.0)
        )
        for r in raw_results
    ]
    return {"retrieved_documents": new_docs}

def extract_contents_node(state: ResearchState) -> dict:
    updated_docs = []
    for doc in state.get("retrieved_documents", []):
        if not doc.content:
            content = extract(doc.url)
            updated_doc = Document(
                url=doc.url,
                title=doc.title,
                content=content,
                score=doc.score
            )
            updated_docs.append(updated_doc)
        else:
            updated_docs.append(doc)
    return {"retrieved_documents": updated_docs}

# Wire up the state graph
workflow = StateGraph(ResearchState)
workflow.add_node("search_articles", search_articles_node)
workflow.add_node("extract_contents", extract_contents_node)

workflow.add_edge(START, "search_articles")
workflow.add_edge("search_articles", "extract_contents")
workflow.add_edge("extract_contents", END)

research_graph = workflow.compile()