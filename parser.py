import re
from dateutil import parser as date_parser
from rapidfuzz import process, fuzz
import datetime

def parse_amount(sms_text: str) -> float:
    """Extract the transaction amount using regex."""
    # Matches patterns like Rs. 500, Rs.500.00, INR 500, Rs 50.50
    pattern = r'(?:Rs\.?|INR)\s*([\d,]+(?:\.\d{1,2})?)'
    match = re.search(pattern, sms_text, re.IGNORECASE)
    if match:
        amount_str = match.group(1).replace(',', '')
        try:
            return float(amount_str)
        except ValueError:
            pass
    return 0.0

def parse_type(sms_text: str) -> str:
    """Determine if the transaction is a debit or credit."""
    text_lower = sms_text.lower()
    debit_keywords = ['debited', 'spent', 'sent out', 'paid', 'deducted']
    credit_keywords = ['credited', 'received', 'added', 'refunded']
    
    for word in debit_keywords:
        if word in text_lower:
            return "debit"
            
    for word in credit_keywords:
        if word in text_lower:
            return "credit"
            
    return "unknown"

def parse_date(sms_text: str) -> str:
    """Extract the date of the transaction and return formatted YYYY-MM-DD."""
    # Common date formats in SMS: dd-mm-yy, dd/mm/yyyy, dd-MMM-yy
    pattern = r'(\d{2}[-/.]\d{2}[-/.]\d{2,4}|\d{2}-(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-\d{2,4})'
    match = re.search(pattern, sms_text, re.IGNORECASE)
    if match:
        date_str = match.group(1)
        try:
            parsed_date = date_parser.parse(date_str, dayfirst=True)
            return parsed_date.strftime("%Y-%m-%d")
        except ValueError:
            pass
            
    # Default to today if extraction fails
    return datetime.date.today().strftime("%Y-%m-%d")

def parse_entity(sms_text: str, t_type: str) -> str:
    """Extract the entity (merchant / sender)."""
    # Simple regex extractions based on common Indian bank templates
    if t_type == "debit":
        # Look for "to [Entity]", "Info: [Entity]"
        match = re.search(r'(?:to|info:|at|towards)\s+([A-Za-z0-9\s]+?)(?:\s+on|\.|$)', sms_text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    elif t_type == "credit":
        # Look for "by [Entity]", "from [Entity]"
        match = re.search(r'(?:by|from)\s+([A-Za-z0-9\s]+?)(?:\s+on|\.|$)', sms_text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
            
    return "Unknown Entity"

def parse_sms(sms_text: str) -> dict:
    """Wrap all parsing into one function returning a structured dictionary."""
    amount = parse_amount(sms_text)
    t_type = parse_type(sms_text)
    date = parse_date(sms_text)
    entity = parse_entity(sms_text, t_type)
    
    return {
        "raw_message": sms_text,
        "amount": amount,
        "type": t_type,
        "date": date,
        "entity": entity,
    }

if __name__ == "__main__":
    mock_sms = [
        "Dear Customer, INR 450.00 is debited to your A/c XX1234 on 06-04-26. Info: Zomato. Available Bal: INR 1000.00",
        "Your A/c no. XX5678 is credited for Rs.50000.00 on 01-04-26 by Salary. Bal Rs.65000.00",
        "Sent Rs.120.00 from A/c XX1234 to Uber on 05-04-26. UPI Ref: 1234567890.",
        "Rs.1299 deducted from your A/c XX9999 towards Amazon Retail on 04-Apr-26. Bal: Rs.5000"
    ]
    
    print("Testing Parser...")
    for sms in mock_sms:
        parsed = parse_sms(sms)
        print(f"\\nRaw: {sms}")
        print(f"Parsed: {parsed}")
