import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class RAGService:

    def __init__(self):
        self.client = OpenAI()

        self.vector_db = chromadb.PersistentClient(
            path="data/chroma"
        )

        self.collection = self.vector_db.get_or_create_collection(
            name="healthcare_sops"
        )

    def create_embedding(self, text: str):

        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )

        return response.data[0].embedding

    def add_document(
    self,
    document_id: str,
    text: str,
    source: str,
    section: str
    ):

        embedding = self.create_embedding(text)

        self.collection.add(
            ids=[document_id],
            documents=[text],
            embeddings=[embedding],
            metadatas=[
                {
                    "source": source,
                    "section": section
                }
            ]
        )

    def search(
    self,
    query: str,
    top_k: int = 3
    ):

        query_embedding = self.create_embedding(query)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        retrieved_context = []

        for i, document in enumerate(results["documents"][0]):

            retrieved_context.append(
                {
                    "source": results["metadatas"][0][i]["source"],
                    "section": results["metadatas"][0][i]["section"],
                    "content": document
                }
            )

        return retrieved_context