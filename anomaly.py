import pandas as pd
from datetime import datetime
import db

def detect_anomalies(transactions=None):
    """
    Analyzes transactions to detect unusually high spending using Median multipliers.
    Returns a list of anomaly dictionaries.
    """
    if transactions is None:
        transactions = db.get_all_transactions()
        
    if not transactions:
        return []
        
    # Convert to DataFrame
    df = pd.DataFrame(transactions)
    
    # Filter only debit transactions
    df_spending = df[df['type'].str.lower() == 'debit'].copy()
    
    if df_spending.empty:
        return []
        
    # Standardize data
    df_spending['amount'] = pd.to_numeric(df_spending['amount'], errors='coerce')
    df_spending = df_spending.dropna(subset=['amount'])
    
    anomalies = []
    
    global_median = df_spending['amount'].median()
    category_medians = df_spending.groupby('category')['amount'].median()
    
    for _, row in df_spending.iterrows():
        cat = row['category']
        amt = row['amount']
        
        c_median = category_medians.get(cat, global_median)
        
        # Anomaly if amt is more than 3x the category median and difference > 500
        if amt > c_median * 3 and (amt - c_median) > 500:
            is_anomaly = True
            reason = f"Unusually high for '{cat}'."
            mean_comparison = c_median
        # Otherwise fallback to global 5x median
        elif amt > global_median * 4 and (amt - global_median) > 1000:
            is_anomaly = True
            reason = "Unusually high compared to overall spending."
            mean_comparison = global_median
        else:
            is_anomaly = False
            
        if is_anomaly:
            anomalies.append({
                "transaction": row.to_dict(),
                "reason": reason,
                "mean_comparison": mean_comparison
            })

    return anomalies

if __name__ == "__main__":
    found_anomalies = detect_anomalies()
    print(f"Found {len(found_anomalies)} anomalies in spending.")
    for a in found_anomalies:
        t = a['transaction']
        print(f"- {t['date']}: spent {t['amount']} at {t['entity']} [{a['reason']}]")
