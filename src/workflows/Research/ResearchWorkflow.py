from langgraph.graph import START , END , StateGraph
from typing import TypedDict , Annotated
from pydantic import BaseModel

class Document (BaseModel):
    url: str                                                                                                                                                                
    title: str                                                                                                                                                          
    content: str                                                                                                                                                        
    score: float = 0.0  

def reduce_docs (old_docs : list[Document] , new_docs : list[Document]) -> list[Document] :
    merged = {doc.url : doc  for doc in old_docs}

    for doc in new_docs:
        if doc.url in merged and doc.score>merged[doc.url].score:
            merged[doc.url] = doc
        else:
            merged[doc.url] = doc

    return list(merged.values())

class ResearchState (TypedDict) :
    original_query : str
    retrieved_documents : Annotated[list[Document] , reduce_docs]

workflow = StateGraph(ResearchState)