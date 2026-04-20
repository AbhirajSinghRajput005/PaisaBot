from parser import parse_sms
from classifier import classify_transaction
from db import init_db, insert_transaction, get_all_transactions

import json

def process_and_store_sms(sms_list):
    """
    End-to-end Week 1 pipeline:
    Parses SMS strings, classifies the extracted data, and stores it in the SQLite database.
    """
    init_db()
    
    for sms in sms_list:
        print(f"\nProcessing: {sms}")
        
        # 1. Parse string using regex and fuzzy matching
        parsed_data = parse_sms(sms)
        
        # 2. Classify if amount > 0
        category = "Unknown"
        if parsed_data["amount"] > 0:
            category = classify_transaction(
                entity=parsed_data["entity"],
                amount=parsed_data["amount"],
                t_type=parsed_data["type"]
            )
        
        print(f"  -> Extracted: {parsed_data}")
        print(f"  -> Category: {category}")
        
        # 3. Store in DB
        success = insert_transaction(
            raw_message=parsed_data["raw_message"],
            amount=parsed_data["amount"],
            t_type=parsed_data["type"],
            date=parsed_data["date"],
            entity=parsed_data["entity"],
            category=category
        )
        
        if success:
            print("  -> Stored in DB successfully.")
        else:
            print("  -> Skipped: Duplicate SMS.")

if __name__ == "__main__":
    mock_dataset = [
        "Dear Customer, INR 450.00 is debited to your A/c XX1234 on 06-04-26. Info: Zomato. Available Bal: INR 1000.00",
        "Your A/c no. XX5678 is credited for Rs.50000.00 on 01-04-26 by Salary. Bal Rs.65000.00",
        "Sent Rs.120.00 from A/c XX1234 to Uber on 05-04-26. UPI Ref: 1234567890.",
        "Rs.1299 deducted from your A/c XX9999 towards Amazon Retail on 04-Apr-26. Bal: Rs.5000",
        "Power bill paid via Paytm, Rs. 2400.00 debited from AC XX1111 on 02-04-26."
    ]
    
    print("=== Starting Week 1 Pipeline Test ===")
    process_and_store_sms(mock_dataset)
    
    print("\n=== Current Database Records ===")
    records = get_all_transactions()
    for r in records:
        print(json.dumps(r, indent=2))
