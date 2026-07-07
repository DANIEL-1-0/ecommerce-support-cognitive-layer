# Case Study: E-Commerce AI Support Cognitive Layer
### Automated Ticket Classification and Auto-Response Drafting using Django and Claude 3.5 Sonnet

This repository demonstrates a production-ready AI cognitive layer integrated into a Django application. The system processes unstructured customer support emails, classifies intent and sentiment, calculates an operational priority score, and generates automated response drafts.

---

## Business Case & Challenge

### The Client Context
An international e-commerce retailer manages a high volume of daily customer tickets.

### The Problem
*   Operational Backlog: Support staff spent hours opening, reading, and manually classifying emails before assigning them to departments.
*   Slow Response Times: Customers experienced up to 24-hour delays for simple queries (refund policies, shipping updates).
*   Inconsistent Responses: Manual draft composition led to varied brand messaging and grammar errors.

### The Solution
A secure Django ticketing agent that:
1.  Ingests legacy raw emails using Pandas.
2.  Sends structured prompt queries to the Anthropic Claude API (using a local simulated fallback when no API keys are loaded).
3.  Parses structured JSON outputs containing intent, sentiment, urgency levels, and priority metrics.
4.  Displays a split-screen dashboard where operators review the cognitive analysis and dispatch edit-approved drafts immediately.

---

## Database Architecture

The system normalizes the data into two relational tables to keep historical analysis separate from raw email inputs:

```mermaid
erDiagram
    CustomerTicket ||--o| TicketAnalysis : analyzed
    
    CustomerTicket {
        int id PK
        string sender
        string subject
        string message
        datetime received_date
    }
    
    TicketAnalysis {
        int id PK
        int ticket_id FK
        string intent
        string urgency
        int priority_score
        string sentiment
        string suggested_reply
        datetime processed_at
    }
```

---

## Data Cleaning & Transformation Rules

The ticketing agent pipeline performs the following tasks:
1.  Subject Standardization: Trims white space and cleans title formatting.
2.  Date Ingestion: Standardizes incoming naive dates to tz-aware datetime stamps.
3.  Cognitive Evaluation: Analyzes the text structure to determine intent categories (Refund, Shipping, Technical, Sales).
4.  Sentiment Extraction: Classifies the client's tone (Positive, Neutral, Negative) to prioritize escalations.

---

## Installation & Local Sandbox Setup

### 1. Configure the Environment
```bash
cd ecommerce-support-cognitive-layer
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Generate Legacy Emails Spreadsheet
Generate the simulated disorganized vendor spreadsheet inside the data/ folder:
```bash
python scripts/generate_email_data.py
```

### 3. Run Database Migrations
Create the SQL database tables:
```bash
python manage.py makemigrations tickets
python manage.py migrate
```

### 4. Execute the Cognitive Agent Pipeline
Run the ticket ingestion and AI analysis command:
```bash
python manage.py run_agent
```
*Note: If no ANTHROPIC_API_KEY is found in your environment, the system automatically uses the local simulator backend to generate structured cognitive outputs.*

### 5. Start Server
```bash
python manage.py runserver
```
Go to http://127.0.0.1:8000/ to view the operations dashboard.

---

## Docker Deployment (Alternative Setup)
If you have Docker Desktop installed, you can spin up the entire setup on localhost:
```bash
docker-compose up --build
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py run_agent
```

---

## Operations Proof: AI Support Console

The dashboard displays overall operations metrics (Total Inbox, Urgent Escalations, Refund and Shipping queries) at the top. Selecting any ticket from the left panel reveals the raw message body and Claude's cognitive output parameters on the right, along with the auto-generated response draft:

![AI Support Dashboard](photos_process/Dashboard.jpg)
