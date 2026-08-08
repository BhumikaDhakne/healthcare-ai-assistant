from app.services.rag_service import RAGService


rag_service = RAGService()

queries = [
    "The phlebotomist has not arrived for home sample collection.",
    "The medicine has not been delivered after four days.",
    "The requested doctor is not available at the hospital.",
]


for query in queries:

    print("\n" + "=" * 70)
    print(f"QUERY: {query}")
    print("=" * 70)

    results = rag_service.search(
        query=query,
        top_k=3
    )

    for i, document in enumerate(results["documents"][0]):

        source = results["metadatas"][0][i]["source"]

        print(f"\nRESULT {i + 1}")
        print(f"SOURCE: {source}")
        print(document[:500])