from __future__ import annotations

import chromadb

from app.src.ResearchAgent.config.settings import settings


def get_collection():
    client = chromadb.PersistentClient(path=settings.storage.chroma_path)
    return client.get_or_create_collection(settings.storage.chroma_collection)


def store_evidence(evidence: list[dict]) -> None:
    """
    Optional semantic store for later retrieval.
    Called only if you want long-term evidence memory.
    """
    if not evidence:
        return

    collection = get_collection()
    ids = [e["id"] for e in evidence if e.get("id")]
    documents = [e.get("supporting_text", "") for e in evidence if e.get("id")]
    metadatas = [
        {
            "source_id": e.get("source_id", ""),
            "source_type": e.get("source_type", "web"),
            "claim": e.get("claim", "")[:500],
        }
        for e in evidence
        if e.get("id")
    ]

    if ids:
        collection.upsert(ids=ids, documents=documents, metadatas=metadatas)