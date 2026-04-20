import faiss
import numpy as np
import os
import pickle
from embedder import process_and_embed_all_transactions, embed_texts
from sentence_transformers import SentenceTransformer

INDEX_PATH = "transactions.index"
METADATA_PATH = "transactions_meta.pkl"

class Retriever:
    def __init__(self):
        self.index = None
        self.metadata = []
        self._load_or_build_index()

    def _load_or_build_index(self):
        if os.path.exists(INDEX_PATH) and os.path.exists(METADATA_PATH):
            print("Loading existing FAISS index...")
            self.index = faiss.read_index(INDEX_PATH)
            with open(METADATA_PATH, "rb") as f:
                self.metadata = pickle.load(f)
        else:
            self.build_index()

    def build_index(self):
        print("Building new FAISS index from the database...")
        transactions, embeddings = process_and_embed_all_transactions()
        
        if not transactions:
            print("No transactions found in database to build index.")
            return

        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        self.metadata = transactions
        
        faiss.write_index(self.index, INDEX_PATH)
        with open(METADATA_PATH, "wb") as f:
            pickle.dump(self.metadata, f)
        print(f"Built index with {len(self.metadata)} transactions.")

    def search(self, query: str, top_k: int = 5):
        if self.index is None or self.index.ntotal == 0:
            return []
            
        print(f"Searching for: '{query}'")
        # Embed the query
        query_embedding = embed_texts([query])
        
        # Search the index
        distances, indices = self.index.search(query_embedding, top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(self.metadata):
                results.append({
                    "transaction": self.metadata[idx],
                    "distance": float(distances[0][i])
                })
        
        return results

if __name__ == "__main__":
    retriever = Retriever()
    # Test a simple query
    results = retriever.search("grocery shopping", top_k=2)
    print("Search results:")
    for res in results:
        t = res["transaction"]
        print(f"- {t['date']}: {t['type']} {t['amount']} at {t['entity']} (Dist: {res['distance']:.2f})")
