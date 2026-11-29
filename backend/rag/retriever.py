
from rag.embedding import client
from rag.vector_store import search_vector_store


def retrieve_knowledge(question, top_k=3):

    # Convert farmer's question into embedding
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=question
    )

    query_embedding = response.embeddings[0].values

    # Search FAISS
    results = search_vector_store(
        query_embedding,
        top_k
    )

    return results
