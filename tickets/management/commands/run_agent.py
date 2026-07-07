from django.core.management.base import BaseCommand
from tickets.models import CustomerTicket, TicketAnalysis
import pandas as pd
import json
import os

class Command(BaseCommand):
    help = "Run the AI Support Agent to parse, classify, and generate response drafts for tickets."

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default='data/raw_emails.xlsx',
            help='Path to the Excel file containing customer emails.'
        )

    def handle(self, *args, **options):
        file_path = options['file']

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"ERROR: File not found at '{file_path}'."))
            return

        try:
            df = pd.read_excel(file_path)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"ERROR reading excel file: {str(e)}"))
            return

        # Check API Key status to toggle between real Anthropic and Local Simulator
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if api_key:
            self.stdout.write(self.style.NOTICE("SUCCESS: ANTHROPIC_API_KEY detected. Connecting to Claude API..."))
            # Import Anthropic client dynamically to prevent import crash if library isn't configured
            from anthropic import Anthropic
            client = Anthropic(api_key=api_key)
        else:
            self.stdout.write(self.style.WARNING("WARNING: No ANTHROPIC_API_KEY found. Running in Local Simulation Mode."))
            client = None

        tickets_processed = 0

        for index, row in df.iterrows():
            sender = str(row.get("Sender", "")).strip()
            subject = str(row.get("Subject", "")).strip()
            message = str(row.get("Message", "")).strip()
            raw_date = str(row.get("Date Received", ""))

            if not sender or sender.lower() == 'nan':
                continue

            try:
                received_date = pd.to_datetime(raw_date).to_pydatetime()
            except Exception:
                continue

            # Load Ticket
            ticket_obj, created = CustomerTicket.objects.get_or_create(
                sender=sender,
                subject=subject,
                message=message,
                defaults={"received_date": received_date}
            )

            # Do not re-analyze already analyzed tickets
            if not created and TicketAnalysis.objects.filter(ticket=ticket_obj).exists():
                continue

            # AI Analysis Phase
            if client:
                # Actual Claude API integration call
                try:
                    prompt = (
                        "Analyze this customer support email. Classify it and draft a response.\n"
                        f"Sender: {sender}\nSubject: {subject}\nMessage: {message}\n\n"
                        "Return ONLY a valid JSON object matching this schema exactly:\n"
                        '{"intent": "Refund|Shipping|Technical|Sales", "urgency": "High|Medium|Low", '
                        '"priority_score": 1-10, "sentiment": "Positive|Neutral|Negative", '
                        '"suggested_reply": "text reply"}'
                    )
                    response = client.messages.create(
                        model="claude-3-5-sonnet-20241022",
                        max_tokens=1000,
                        system="You are a customer service support system. Return only structured JSON data.",
                        messages=[{"role": "user", "content": prompt}]
                    )
                    ai_data = json.loads(response.content[0].text)
                    intent = ai_data.get("intent", "Sales")
                    urgency = ai_data.get("urgency", "Low")
                    priority_score = int(ai_data.get("priority_score", 3))
                    sentiment = ai_data.get("sentiment", "Neutral")
                    suggested_reply = ai_data.get("suggested_reply", "")
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"API Error at row {index}: {str(e)}. Falling back to simulation..."))
                    # Fallback to local simulation if API fails midway
                    intent, urgency, priority_score, sentiment, suggested_reply = self.simulate_analysis(subject, message)
            else:
                # Simulating Claude 3.5 structured JSON output locally
                intent, urgency, priority_score, sentiment, suggested_reply = self.simulate_analysis(subject, message)

            # Save Analysis relation
            TicketAnalysis.objects.create(
                ticket=ticket_obj,
                intent=intent,
                urgency=urgency,
                priority_score=priority_score,
                sentiment=sentiment,
                suggested_reply=suggested_reply
            )

            tickets_processed += 1

        self.stdout.write(self.style.SUCCESS(f"AGENT PIPELINE FINISHED! Total tickets processed: {tickets_processed}"))

    def simulate_analysis(self, subject, message):
        """
        Local simulated parser mimicking Claude 3.5 cognitive output.
        Identifies keyword signals and compiles structured support drafts.
        """
        text_to_analyze = (subject + " " + message).lower()

        if "refund" in text_to_analyze or "broken" in text_to_analyze or "wrong" in text_to_analyze or "damaged" in text_to_analyze:
            intent = "Refund"
            urgency = "High"
            priority_score = 9
            sentiment = "Negative"
            suggested_reply = (
                "Dear Customer,\n\n"
                "We sincerely apologize for the inconvenience caused. We have processed a return request "
                "for your order. A full refund should reflect in your account within 3-5 business days. "
                "You do not need to return the damaged item.\n\n"
                "Best regards,\nCustomer Support Team"
            )
        elif "where" in text_to_analyze or "package" in text_to_analyze or "tracking" in text_to_analyze or "shipping" in text_to_analyze:
            intent = "Shipping"
            urgency = "Medium"
            priority_score = 5
            sentiment = "Neutral"
            suggested_reply = (
                "Dear Customer,\n\n"
                "Thank you for contacting us. Your package is currently transit with the carrier. "
                "You will receive an automated tracking update email within 24 hours. "
                "If the tracking does not update by tomorrow morning, please let us know.\n\n"
                "Best regards,\nCustomer Support Team"
            )
        elif "checkout" in text_to_analyze or "login" in text_to_analyze or "reset" in text_to_analyze or "server error" in text_to_analyze:
            intent = "Technical"
            urgency = "High"
            priority_score = 8
            sentiment = "Negative"
            suggested_reply = (
                "Dear Customer,\n\n"
                "We are sorry to hear you are facing login issues. Our engineering team is currently investigating "
                "a temporary cache database sync lag. I have reset your session on our end. Please try logging in again "
                "now using a private browser tab.\n\n"
                "Best regards,\nTechnical Operations Team"
            )
        else:
            intent = "Sales"
            urgency = "Low"
            priority_score = 3
            sentiment = "Positive"
            suggested_reply = (
                "Dear Customer,\n\n"
                "Thank you for your interest in wholesale bulk purchases. We offer structured discounts starting at "
                "15 units. A sales manager has been notified and will email you our complete catalog "
                "within the next business hour.\n\n"
                "Best regards,\nSales Inquiries Team"
            )

        return intent, urgency, priority_score, sentiment, suggested_reply
