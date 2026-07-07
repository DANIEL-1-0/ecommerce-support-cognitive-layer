from django.shortcuts import render, get_object_or_404
from tickets.models import CustomerTicket, TicketAnalysis
from django.db.models import Count

def dashboard_view(request):
    tickets_list = CustomerTicket.objects.all().order_by('-received_date')

    # Selected ticket for split view (defaults to latest)
    selected_id = request.GET.get('ticket_id')
    selected_ticket = None
    if selected_id:
        try:
            selected_ticket = CustomerTicket.objects.get(id=selected_id)
        except CustomerTicket.DoesNotExist:
            pass
            
    if not selected_ticket:
        selected_ticket = tickets_list.first()

    # Calculate metrics
    total_tickets = CustomerTicket.objects.count()
    high_urgency = TicketAnalysis.objects.filter(urgency='High').count()
    refund_intent = TicketAnalysis.objects.filter(intent='Refund').count()
    shipping_intent = TicketAnalysis.objects.filter(intent='Shipping').count()

    context = {
        "tickets": tickets_list,
        "selected_ticket": selected_ticket,
        "total_tickets": total_tickets,
        "high_urgency_count": high_urgency,
        "refund_count": refund_intent,
        "shipping_count": shipping_intent
    }
    return render(request, 'tickets/dashboard.html', context)
