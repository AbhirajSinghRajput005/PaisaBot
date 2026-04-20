import sqlite3
from sentence_transformers import SentenceTransformer
import db
import os

model = SentenceTransformer('all-MiniLM-L6-v2')

def create_transaction_text(t):
    """
    Format a transaction into a descriptive text suitable for semantic retrieval.
    """
    t_type = "spent" if t['type'].lower() == "debit" else "received"
    entity = t['entity'] if t['entity'] else "Unknown Entity"
    category = t['category'] if t['category'] else "Uncategorized"
    
    text = f"On {t['date']}, {t_type} {t['amount']} at/from {entity}. Category: {category}."
    return text

def embed_texts(texts):
    """
    Generate embeddings for a list of texts using SentenceTransformer.
    """
    print(f"Embedding {len(texts)} texts...")
    embeddings = model.encode(texts, convert_to_numpy=True)
    return embeddings

def process_and_embed_all_transactions():
    """
    Fetch all transactions from DB, format them as text, and embed them.
    Returns the transactions and their corresponding embeddings.
    """
    transactions = db.get_all_transactions()
    
    if not transactions:
        return [], []
        
    texts = [create_transaction_text(t) for t in transactions]
    embeddings = embed_texts(texts)
    
    return transactions, embeddings

if __name__ == "__main__":
    txs, emb = process_and_embed_all_transactions()
    print(f"Processed {len(txs)} transactions.")
    if len(emb) > 0:
        print(f"Embedding shape: {emb.shape}")
