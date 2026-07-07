from django.db import models

class CustomerTicket(models.Model):
    sender = models.CharField(max_length=254)
    subject = models.CharField(max_length=255)
    message = models.TextField()
    received_date = models.DateTimeField()

    def __str__(self):
        return f"{self.sender} - {self.subject[:30]}"


class TicketAnalysis(models.Model):
    ticket = models.OneToOneField(CustomerTicket, on_delete=models.CASCADE, related_name="analysis")
    intent = models.CharField(max_length=50)
    urgency = models.CharField(max_length=20)
    priority_score = models.IntegerField()
    sentiment = models.CharField(max_length=50)
    suggested_reply = models.TextField()
    processed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Analysis for: {self.ticket.id} - Priority: {self.priority_score}"
