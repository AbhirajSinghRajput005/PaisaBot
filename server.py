from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import pandas as pd
import json
from dotenv import load_dotenv

from parser import parse_sms
from classifier import classify_transaction
from db import insert_transaction, get_all_transactions
from anomaly import detect_anomalies
from charts import generate_category_pie_chart, generate_timeline_bar_chart
from embedder import process_and_embed_all_transactions
from qa_chain import QAChain

load_dotenv()

app = FastAPI()

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI
qa = QAChain()

class SMSRequest(BaseModel):
    raw_text: str

class ChatRequest(BaseModel):
    message: str
    history: list = []

@app.post("/api/ingest")
async def ingest_sms(request: SMSRequest):
    raw_text = request.raw_text
    if not raw_text.strip():
        raise HTTPException(status_code=400, detail="Please input some SMS texts.")
        
    messages = [m.strip() for m in raw_text.split('\n') if m.strip()]
    output_log = []
    
    for sms in messages:
        parsed_data = parse_sms(sms)
        category = "Unknown"
        if parsed_data["amount"] > 0:
            category = classify_transaction(parsed_data["entity"], parsed_data["amount"], parsed_data["type"])
            
        success = insert_transaction(
            parsed_data["raw_message"], parsed_data["amount"], parsed_data["type"], 
            parsed_data["date"], parsed_data["entity"], category
        )
        
        status = "Stored" if success else "Duplicate (Skipped)"
        output_log.append(f"[{status}] {parsed_data['date']}: {parsed_data['type']} {parsed_data['amount']} @ {parsed_data['entity']} -> {category}")
        
    return {"status": "Ingestion Complete!", "log": output_log}

@app.post("/api/chat")
async def chat(request: ChatRequest):
    if not os.environ.get("GOOGLE_API_KEY") and not os.environ.get("GEMINI_API_KEY"):
        return {"response": "Error: Google / Gemini API key is not set in `.env`."}
    
    response = qa.ask(request.message)
    return {"response": response}

@app.get("/api/dashboard")
async def get_dashboard():
    # 1. Update Index via Embedder & Retriever
    process_and_embed_all_transactions()
    qa.retriever.build_index() # Rebuild FAISS index
    
    # 2. Get Transaction Dataframe
    transactions = get_all_transactions()
    df = pd.DataFrame(transactions)
    if not df.empty:
        cols = [c for c in ['date', 'entity', 'amount', 'type', 'category'] if c in df.columns]
        df_json = df[cols].to_dict(orient="records")
    else:
        df_json = []
    
    # 3. Generate charts (as dicts for FastAPI JSON response)
    pie_fig = generate_category_pie_chart()
    bar_fig = generate_timeline_bar_chart()
    
    # Use to_json() + json.loads() for robust FastAPI serialization
    pie_data = json.loads(pie_fig.to_json()) if pie_fig else None
    bar_data = json.loads(bar_fig.to_json()) if bar_fig else None
    
    # 4. Detect anomalies
    found_anomalies = detect_anomalies()
    
    return {
        "pie_chart": pie_data,
        "bar_chart": bar_data,
        "anomalies": found_anomalies,
        "transactions": df_json
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
