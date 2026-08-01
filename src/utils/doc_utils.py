from pydantic import BaseModel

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