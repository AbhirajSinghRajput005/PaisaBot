from transformers import pipeline
import warnings

# Suppress some common huggingface warnings
warnings.filterwarnings("ignore", category=UserWarning)

# We load the model lazily so it doesn't block the initial imports
_classifier = None
# Define standard categories for personal finance
CATEGORIES = [
    "Food & Dining",
    "Shopping",
    "Travel & Transport",
    "Utilities & Bills",
    "Entertainment",
    "Health",
    "Salary & Income",
    "Investment",
    "Transfer & miscellaneous"
]

def get_classifier():
    """Initialize and return the zero-shot classification pipeline."""
    global _classifier
    if _classifier is None:
        print("Loading classification model (facebook/bart-large-mnli)...")
        # Initialize zero-shot-classification pipeline with the free BART model
        _classifier = pipeline(
            "zero-shot-classification", 
            model="facebook/bart-large-mnli", 
            device=-1 # CPU by default, change to 0 if you have a GPU
        )
    return _classifier

def classify_transaction(entity: str, amount: float, t_type: str) -> str:
    """
    Classify a transaction into one of the predefined CATEGORIES.
    Uses the entity name and amount to determine context.
    """
    if not entity:
        return "Transfer & miscellaneous"

    # Contextual string to help the model
    text_to_classify = f"A {t_type} transaction for {entity} amount {amount}"
    
    clf = get_classifier()
    result = clf(text_to_classify, CATEGORIES)
    
    # The pipeline returns scores sorted in descending order, we pick the highest
    top_category = result["labels"][0]
    return top_category

if __name__ == "__main__":
    # Test cases
    test_cases = [
        {"entity": "Zomato", "amount": 450.00, "t_type": "debit"},
        {"entity": "Uber", "amount": 120.00, "t_type": "debit"},
        {"entity": "Salary", "amount": 50000.00, "t_type": "credit"},
        {"entity": "Amazon Retail", "amount": 1299.00, "t_type": "debit"},
        {"entity": "Jio Recharge", "amount": 299.00, "t_type": "debit"}
    ]
    
    print("Testing classifier...")
    for tc in test_cases:
        cat = classify_transaction(tc['entity'], tc['amount'], tc['t_type'])
        print(f"Entity: {tc['entity']:<15} -> Category: {cat}")
