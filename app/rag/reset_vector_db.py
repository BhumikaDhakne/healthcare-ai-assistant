import chromadb


client = chromadb.PersistentClient(
    path="data/chroma"
)

try:
    client.delete_collection("healthcare_sops")
    print("Vector collection deleted successfully.")

except Exception:
    print("Vector collection did not exist.")