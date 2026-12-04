
import chromadb
from app.config import CHROMA_DIR, COLLECTION_NAME

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

print("ChromaDB path:", CHROMA_DIR)

collections = client.list_collections()

print("Available collections:", collections)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)

print("Collection name:", COLLECTION_NAME)
print("Total documents:", collection.count())

data = collection.get(
    include=["documents", "metadatas"]
)

for i, document in enumerate(data["documents"]):
    print("\nDocument:", i + 1)
    print(document)
    print("Metadata:", data["metadatas"][i])
