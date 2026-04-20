import gradio as gr
import os
import pandas as pd
from dotenv import load_dotenv

from parser import parse_sms
from classifier import classify_transaction
from db import insert_transaction, get_all_transactions
from anomaly import detect_anomalies
from charts import generate_category_pie_chart, generate_timeline_bar_chart
from embedder import process_and_embed_all_transactions
from retriever import Retriever
from qa_chain import QAChain

load_dotenv()

# Initialize AI
qa = QAChain()

# Custom Styling (Glassmorphism + Premium look)
premium_css = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');
body {
    background: linear-gradient(-45deg, #09090b, #18181b, #27272a, #09090b);
    background-size: 400% 400%;
    animation: gradientBG 15s ease infinite;
    color: #f4f4f5;
    font-family: 'Inter', sans-serif !important;
}
@keyframes gradientBG {
    0% {background-position: 0% 50%;}
    50% {background-position: 100% 50%;}
    100% {background-position: 0% 50%;}
}
.gradio-container {
    background: rgba(24, 24, 27, 0.4) !important;
    backdrop-filter: blur(24px) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 24px !important;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.6) !important;
    padding: 2rem !important;
    margin-top: 2rem !important;
    margin-bottom: 2rem !important;
}
button.primary {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 12px !important;
    color: white !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    transition: all 0.3s ease !important;
}
button.primary:hover {
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 10px 25px -5px rgba(124, 58, 237, 0.5) !important;
}
.tabs button {
    border-radius: 12px 12px 0 0 !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
}
.tabs button.selected {
    border-top: 2px solid #8b5cf6 !important;
}
/* Enhance Dataframes and Textboxes to be slightly transparent */
tr:nth-child(even) { background: rgba(255,255,255,0.02) !important; }
textarea, input { background: rgba(0,0,0,0.2) !important; border: 1px solid rgba(255,255,255,0.1) !important; }
"""

def handle_sms_ingestion(raw_text):
    if not raw_text.strip():
        return "Please input some SMS texts.", ""
        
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
        
    return "Ingestion Complete!", "\n".join(output_log)

def handle_chat(message, history):
    # Attempt to re-initialize if it was missing the key last time
    if not hasattr(qa, 'model') or not qa.model:
        qa.__init__()
        
    if not os.environ.get("GOOGLE_API_KEY") and not os.environ.get("GEMINI_API_KEY"):
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": "Error: Google / Gemini API key is not set in `.env`."})
        return "", history
    
    response = qa.ask(message)
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": response})
    return "", history

def refresh_dashboard():
    # 1. Update Index via Embedder & Retriever
    process_and_embed_all_transactions()
    qa.retriever.build_index() # Rebuild FAISS index
    
    # 2. Get Transaction Dataframe
    transactions = get_all_transactions()
    df = pd.DataFrame(transactions)
    if not df.empty:
        # Keep only relevant columns
        cols = [c for c in ['date', 'entity', 'amount', 'type', 'category'] if c in df.columns]
        df = df[cols]
    else:
        df = pd.DataFrame(columns=['date', 'entity', 'amount', 'type', 'category'])
    
    # 3. Generate charts
    pie = generate_category_pie_chart()
    bar = generate_timeline_bar_chart()
    
    # 4. Detect anomalies
    anomalies = detect_anomalies()
    anomaly_text = "### 🚨 Anomaly Alerts\n"
    if anomalies:
        for a in anomalies:
            t = a['transaction']
            anomaly_text += f"- **{t['date']}**: <span style='color:#ef4444'>{t['amount']}</span> @ {t['entity']} | *{a['reason']}*\n"
    else:
        anomaly_text += "<span style='color:#10b981'>✅ All spending looks normal! No anomalies detected.</span>"
        
    return pie, bar, anomaly_text, df

# Build Gradio UI
theme = gr.themes.Soft(
    primary_hue="violet",
    secondary_hue="indigo",
    font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"]
)

with gr.Blocks(theme=theme, css=premium_css, title="Personal Finance Copilot") as app:
    gr.Markdown("<h1 style='text-align: center; margin-bottom: 0px;'>💸 Personal Finance Copilot</h1><p style='text-align: center; color: rgba(255,255,255,0.7);'>Your AI-powered RAG financial manager.</p>")
    
    with gr.Tabs():
        # TAB 1: Ingest
        with gr.Tab("📱 Ingest SMS"):
            gr.Markdown("Paste bank/UPI SMS messages below (one per line).")
            with gr.Row():
                sms_input = gr.Textbox(lines=5, placeholder="Rs.1299 deducted from your A/c XX9999 towards Amazon...", label="Raw SMS Data")
            process_btn = gr.Button("Process & Store", variant="primary")
            with gr.Row():
                ingest_status = gr.Textbox(label="Status")
                ingest_log = gr.Textbox(lines=5, label="Processing Log")
            
            process_btn.click(handle_sms_ingestion, inputs=[sms_input], outputs=[ingest_status, ingest_log])
            
        # TAB 2: Chat
        with gr.Tab("💬 Financial Copilot (RAG)"):
            chatbot = gr.Chatbot(label="Gemini Copilot")
            with gr.Row():
                chat_input = gr.Textbox(label="Ask about your finances", placeholder="e.g. 'How much did I spend in April?'", scale=4)
                chat_btn = gr.Button("Send", variant="primary", scale=1)
            
            chat_input.submit(handle_chat, inputs=[chat_input, chatbot], outputs=[chat_input, chatbot])
            chat_btn.click(handle_chat, inputs=[chat_input, chatbot], outputs=[chat_input, chatbot])
            
        # TAB 3: Dashboard
        with gr.Tab("📊 Analytics Dashboard"):
            refresh_btn = gr.Button("Refresh Dashboard", variant="primary")
            anomaly_display = gr.Markdown("### 🚨 Anomaly Alerts\nClick Refresh to load anomalies.")
            
            with gr.Row():
                with gr.Column(scale=1):
                    pie_display = gr.Plot(label="Spending by Category")
                with gr.Column(scale=2):
                    bar_display = gr.Plot(label="Spending over Time")
            
            gr.Markdown("### 📜 Recent Transactions")
            transactions_display = gr.Dataframe(label="Transaction History", interactive=False)
                
            refresh_outputs = [pie_display, bar_display, anomaly_display, transactions_display]
            refresh_btn.click(refresh_dashboard, inputs=[], outputs=refresh_outputs)
            # Load dashboard on init
            app.load(refresh_dashboard, inputs=[], outputs=refresh_outputs)

if __name__ == "__main__":
    app.launch()
