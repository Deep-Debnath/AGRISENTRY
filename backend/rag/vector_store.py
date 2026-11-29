
import faiss
import numpy as np
import json
import os


def save_vector_store(chunks, embeddings):

    # Convert embeddings into NumPy float32 format
    vectors = np.array(embeddings, dtype=np.float32)

    # Normalize vectors for cosine similarity
    faiss.normalize_L2(vectors)

    # Create FAISS index
    dimension = vectors.shape[1]
    index = faiss.IndexFlatIP(dimension)

    # Add vectors to the index
    index.add(vectors)

    # Create storage directory
    os.makedirs("vector_store", exist_ok=True)

    # Save FAISS index
    faiss.write_index(
        index,
        "vector_store/agriculture.index"
    )

    # Save original text and page information
    with open(
        "vector_store/agriculture_metadata.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(chunks, file, ensure_ascii=False, indent=4)

    print("FAISS vector store saved successfully!")
    print("Total vectors stored:", index.ntotal)


def search_vector_store(query_embedding, top_k=3):

    # Load saved FAISS index
    index = faiss.read_index(
        "vector_store/agriculture.index"
    )

    # Load original text metadata
    with open(
        "vector_store/agriculture_metadata.json",
        "r",
        encoding="utf-8"
    ) as file:
        chunks = json.load(file)

    # Convert query embedding to NumPy
    query_vector = np.array(
        [query_embedding],
        dtype=np.float32
    )

    # Normalize query vector
    faiss.normalize_L2(query_vector)

    # Search for similar vectors
    scores, indices = index.search(query_vector, top_k)

    results = []

    for score, index_position in zip(scores[0], indices[0]):

        if index_position == -1:
            continue

        results.append({
            "score": float(score),
            "page": chunks[index_position]["page"],
            "text": chunks[index_position]["text"]
        })

    return results
