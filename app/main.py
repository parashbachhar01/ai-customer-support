from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from app.database import init_db, SessionLocal
from app.models import Customer, Order, Ticket, Message
from app.agent import SupportAgent

BASE_DIR = Path(__file__).resolve().parent.parent
app = FastAPI(title="AI Customer Support Agent", version="1.0.0")
agent = SupportAgent()

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def home():
    return FileResponse(
        BASE_DIR / "static" / "index.html",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
    )

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/customer/{customer_id}")
def get_customer(customer_id: str):
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(
            Customer.customer_id == customer_id
        ).first()
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return {"customer_id": customer.customer_id, "name": customer.name}
    finally:
        db.close()

@app.get("/api/orders/{order_id}")
def get_order(order_id: str):
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.order_id == order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return {
            "order_id": order.order_id, "customer_id": order.customer_id,
            "product": order.product, "status": order.status,
            "total": order.total, "tracking_number": order.tracking_number
        }
    finally:
        db.close()

@app.get("/api/tickets")
def list_tickets():
    db = SessionLocal()
    try:
        return [
            {"ticket_id": t.ticket_id, "customer_id": t.customer_id,
             "category": t.category, "status": t.status,
             "summary": t.summary}
            for t in db.query(Ticket).order_by(Ticket.id.desc()).all()
        ]
    finally:
        db.close()

class ChatRequest(BaseModel):
    message: str
    customer_id: str = "CUST-1001"

@app.post("/api/chat")
def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(
            Customer.customer_id == request.customer_id
        ).first()
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        result = agent.handle(request.message, customer, db)
        db.add(Message(
            customer_id=customer.customer_id,
            role="user", content=request.message
        ))
        db.add(Message(
            customer_id=customer.customer_id,
            role="assistant", content=result["reply"]
        ))
        db.commit()
        return result
    finally:
        db.close()
