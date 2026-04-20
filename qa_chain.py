import os
from dotenv import load_dotenv
import google.generativeai as genai
from retriever import Retriever
from embedder import create_transaction_text

# Load environment variables from .env file
load_dotenv()

class QAChain:
    def __init__(self):
        self.retriever = Retriever()
        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        
        try:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel("gemini-flash-latest")
        except Exception as e:
            print("Warning: Could not initialize Gemini LLM. Exception:", e)
            self.model = None
            
        self.prompt_template = """
You are a helpful Personal Finance Copilot. You analyze recent bank transactions to answer the user's question.

Here is the retrieved context (recent relevant transactions):
{context}

Question: {question}

If the context does not contain enough information to answer the question, state that clearly instead of guessing.
Keep your response concise and structured.

Answer:
"""

    def ask(self, question: str):
        if not self.model:
            return "Please set GEMINI_API_KEY environment variable to use the QA functionality."
            
        # Retrieve relevant context
        search_results = self.retriever.search(question, top_k=10)
        
        if not search_results:
            return "You don't have any transactions recorded yet."
            
        # Build context string
        context_lines = []
        for res in search_results:
            t = res["transaction"]
            context_lines.append(f"- {create_transaction_text(t)}")
            
        context = "\n".join(context_lines)
        
        # Format prompt
        print("Thinking...")
        prompt = self.prompt_template.format(context=context, question=question)
        
        # Call LLM natively
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"❌ Gemini API Error: {str(e)}\n(This means your API key was rejected by Google for this model. Please check: https://aistudio.google.com/app/apikey)"

if __name__ == "__main__":
    qa = QAChain()
    
    # Test only if api key exists
    if os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
        query = "How much did I spend on groceries recently?"
        print(f"\nQuestion: {query}")
        ans = qa.ask(query)
        print(f"\nAnswer: {ans}")
    else:
        print("\nGEMINI_API_KEY not found in environment. Skipping LLM test.")
