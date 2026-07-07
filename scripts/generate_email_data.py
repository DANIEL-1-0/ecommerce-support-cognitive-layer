import pandas as pd
import os
from datetime import datetime, timedelta

os.makedirs("data", exist_ok=True)

# Predefined templates for generating 60 realistic messy customer emails
email_templates = [
    {
        "subject": "REFUND REQUEST ORDER #5543",
        "body": "I received my product yesterday but it is completely broken. The glass is cracked. I need a full refund to my card immediately.",
        "intent": "Refund"
    },
    {
        "subject": "Where is my package??",
        "body": "Hi, I ordered 5 days ago and my tracking number hasn't updated. Can you check where it is? Order ID: 9942.",
        "intent": "Shipping"
    },
    {
        "subject": "checkout page not working",
        "body": "I am trying to buy the running shoes but the checkout button is grayed out and won't let me click it. Please fix this.",
        "intent": "Technical"
    },
    {
        "subject": "wholesale question",
        "body": "Hello, I run a retail store in Miami and I want to know if you offer bulk pricing or wholesale accounts? Thanks.",
        "intent": "Sales"
    },
    {
        "subject": "Wrong item delivered!!",
        "body": "You sent me the blue shirt instead of the red one. This is a gift for my son's birthday tomorrow. I need a refund or a replacement ASAP.",
        "intent": "Refund"
    },
    {
        "subject": "change shipping address",
        "body": "I put the wrong zip code on my order #4002. Can you please change it to 33101 before it ships out today? Thank you.",
        "intent": "Shipping"
    },
    {
        "subject": "cant login to my account",
        "body": "Every time I try to reset my password the site says internal server error. Can you reset it for me? My email is registered.",
        "intent": "Technical"
    },
    {
        "subject": "size guide query",
        "body": "Is the classic jacket true to size or should I size up? I am 6 feet tall and 180 lbs. Let me know.",
        "intent": "Sales"
    }
]

senders = ["john.doe", "mary.smith", "david.jones", "linda.taylor", "james.brown", "patricia.wilson", "robert.miller", "barbara.davis"]
domains = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com"]

emails_data = []
for i in range(1, 61):  # 60 emails
    template = email_templates[(i - 1) % len(email_templates)]
    sender = f"{senders[i % len(senders)]}{i}@{domains[i % len(domains)]}"
    
    # Inconsistent casings and spacing in subjects
    subject = template["subject"]
    if i % 3 == 0:
        subject = f"  {subject.upper()}  "
    elif i % 3 == 1:
        subject = subject.lower()
        
    # Date received range
    date_val = (datetime.now() - timedelta(days=60 - i)).strftime("%Y-%m-%d %H:%M:%S")
    
    emails_data.append({
        "Sender": sender,
        "Subject": subject,
        "Message": template["body"],
        "Date Received": date_val
    })

# Export to Excel
df = pd.DataFrame(emails_data)
df.to_excel("data/raw_emails.xlsx", index=False)

print("SUCCESS: Legacy raw email spreadsheet data/raw_emails.xlsx generated successfully with 60 entries!")
