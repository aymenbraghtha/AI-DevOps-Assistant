
import requests
import uuid
import os
from pathlib import Path
from qdrant_client import QdrantClient, models


# Configuration
BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
QDRANT_DIR = BASE_DIR / "qdrant_db"

OLLAMA_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434"
).rstrip("/") + "/api/embed"

EMBED_MODEL = "nomic-embed-text"
COLLECTION_NAME = "devops_knowledge"
VECTOR_SIZE = 768


# Generation des embeddings
def generate_embedding(text, prefix):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": EMBED_MODEL,
            "input": f"{prefix}: {text}"
        },
        timeout=120
    )

    response.raise_for_status()

    vector = response.json()["embeddings"][0]

    if len(vector) != VECTOR_SIZE:
        raise ValueError("Invalid vector dimension")

    return vector


# Connexion a Qdrant
client = QdrantClient(path=str(QDRANT_DIR))


# Creation de la collection
def initialize_collection():

    if not client.collection_exists(COLLECTION_NAME):

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )

    print("Qdrant collection ready")


# Indexation des documents
def index_documents():

    files = sorted(KNOWLEDGE_DIR.glob("*.txt"))

    if not files:
        raise ValueError("No documents found")

    for file in files:

        content = file.read_text(
            encoding="utf-8-sig"
        ).strip()

        if not content:
            continue

        embedding = generate_embedding(
            content,
            "search_document"
        )

        document_id = str(
            uuid.uuid5(uuid.NAMESPACE_URL, file.name)
        )

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                models.PointStruct(
                    id=document_id,
                    vector=embedding,
                    payload={
                        "source": file.name,
                        "content": content
                    }
                )
            ]
        )

        print(f"Document indexed: {file.name}")
        print(f"Vector dimension: {len(embedding)}")

    count = client.count(
        collection_name=COLLECTION_NAME,
        exact=True
    ).count

    print(f"\nTotal documents: {count}")


# Recherche semantique
def search_knowledge(query, top_k=2):

    embedding = generate_embedding(
        query,
        "search_query"
    )

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=embedding,
        limit=top_k,
        with_payload=True
    ).points

    return results


# Test du moteur RAG
if __name__ == "__main__":

    try:

        print("=== AI DevOps RAG Engine ===\n")

        initialize_collection()

        index_documents()

        query = "Kubernetes pod crashed"

        print(f"\nSearch query: {query}")

        results = search_knowledge(query)

        for result in results:

            print(f"\nSource: {result.payload['source']}")
            print(f"Score: {result.score:.4f}")
            print(result.payload["content"])
            print("-" * 50)

    except Exception as error:

        print(f"RAG error: {error}")

    finally:

        client.close()
