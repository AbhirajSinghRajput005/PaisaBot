# 💸 Personal Finance Copilot

Personal Finance Copilot is an AI-powered financial management application designed to simplify expense tracking and provide deep insights into your spending habits. By leveraging RAG (Retrieval-Augmented Generation) and advanced anomaly detection, it transforms your raw transaction data into actionable financial intelligence.

## 🚀 Key Features

- **📱 SMS Ingestion**: Easily parse and store bank alerts and UPI transaction messages.
- **💬 AI Financial Assistant**: Chat with your data using natural language to ask questions like *"How much did I spend on groceries last month?"* or *"Am I overspending on dining?"*
- **📊 Analytics Dashboard**: Visual representations of your spending by category and over time using interactive Plotly charts.
- **🚨 Anomaly Detection**: Automatically flags unusual spending patterns using machine learning (Isolation Forest) to help you stay on track.
- **💎 Premium UI**: A modern, glassmorphic interface built with Gradio, featuring smooth transitions and dark mode aesthetics.

## 🛠️ Tech Stack

- **Frontend**: [Gradio](https://gradio.app/) with custom Glassmorphism CSS.
- **LLM**: [Google Gemini Pro](https://aistudio.google.com/) via LangChain.
- **RAG Engine**: [LangChain](https://www.langchain.com/), [FAISS](https://github.com/facebookresearch/faiss) (Vector Store), and [Sentence Transformers](https://sbert.net/) (Embeddings).
- **Database**: [SQLite](https://sqlite.org/) for structured storage and [Pandas](https://pandas.pydata.org/) for data manipulation.
- **Visualization**: [Plotly](https://plotly.com/python/) for interactive charts.
- **ML Engine**: [Scikit-learn](https://scikit-learn.org/) (Isolation Forest for anomaly detection).

## ⚙️ Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/AbhirajSinghRajput005/PaisaBot.git
   cd PaisaBot
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Create a `.env` file in the root directory and add your Gemini API Key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

4. **Run the Application**:
   ```bash
   python app.py
   ```

## 🔒 Privacy Note
This application processes your data locally and only sends necessary context to the LLM (Gemini) for natural language queries. Your financial data remains in your local SQLite database.
