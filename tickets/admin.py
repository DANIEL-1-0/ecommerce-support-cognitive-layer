from django.contrib import admin
from .models import CustomerTicket, TicketAnalysis

@admin.register(CustomerTicket)
class CustomerTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender', 'subject', 'received_date')
    search_fields = ('sender', 'subject')


@admin.register(TicketAnalysis)
class TicketAnalysisAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'intent', 'urgency', 'priority_score', 'sentiment')
    list_filter = ('intent', 'urgency', 'sentiment')
    search_fields = ('ticket__sender', 'ticket__subject')
