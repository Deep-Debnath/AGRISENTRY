
from dotenv import load_dotenv
from rag.retriever import retrieve_knowledge

load_dotenv()

question = "Why are my tomato leaves developing brown spots?"

results = retrieve_knowledge(question, top_k=2)

print("\nFarmer's question:", question)

for i, result in enumerate(results, start=1):

    print(f"\n--- Result {i} ---")
    print("Similarity:", round(result["score"], 4))
    print("Page:", result["page"])
    print("Information:")
    print(result["text"][:500])