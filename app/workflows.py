import uuid
from app.models import Ticket, Order

def classify_complaint(message: str) -> str:
    text = message.lower()
    if any(x in text for x in ["refund", "money back", "return"]):
        return "refund"
    if any(x in text for x in ["delivery", "shipping", "where is", "not received", "late"]):
        return "delivery"
    if any(x in text for x in ["payment", "charged", "billing"]):
        return "payment"
    if any(x in text for x in ["broken", "damaged", "not working", "defect"]):
        return "product_issue"
    return "general"

def find_order_id(message: str):
    import re
    match = re.search(r"\bORD-\d+\b", message.upper())
    return match.group(0) if match else None

def create_ticket(db, customer_id: str, category: str, summary: str):
    ticket = Ticket(
        ticket_id=f"TKT-{uuid.uuid4().hex[:8].upper()}",
        customer_id=customer_id,
        category=category,
        status="open",
        summary=summary[:500]
    )
    db.add(ticket)
    db.flush()
    return ticket

def lookup_order(db, order_id: str, customer_id: str):
    return db.query(Order).filter(
        Order.order_id == order_id,
        Order.customer_id == customer_id
    ).first()
