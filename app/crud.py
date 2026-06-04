from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, schemas
import uuid
from datetime import datetime

# --- User CRUD ---
def get_user(db: Session, user_id: str):
    return db.query(models.User).filter(models.User.id == user_id).first()

# --- Product CRUD ---
def get_product(db: Session, product_id: str):
    return db.query(models.Product).filter(models.Product.id == product_id).first()

def search_products(db: Session, query: str = None, category: str = None):
    db_query = db.query(models.Product)
    if category and category.lower() != "all":
        db_query = db_query.filter(models.Product.category.ilike(category))
    if query:
        db_query = db_query.filter(
            (models.Product.name.ilike(f"%{query}%")) | 
            (models.Product.description.ilike(f"%{query}%"))
        )
    return db_query.all()

# --- Order CRUD ---
def get_order(db: Session, order_id: str):
    return db.query(models.Order).filter(models.Order.id.ilike(order_id)).first()

# --- Refund CRUD ---
def get_refund(db: Session, refund_id: str):
    return db.query(models.Refund).filter(models.Refund.id.ilike(refund_id)).first()

def get_refund_by_order(db: Session, order_id: str):
    return db.query(models.Refund).filter(models.Refund.order_id.ilike(order_id)).first()

# --- Escalation CRUD ---
def create_escalation(db: Session, escalation: schemas.EscalationCreate):
    db_esc = models.Escalation(
        id=f"ESC-{datetime.now().strftime('%Y')}-{uuid.uuid4().hex[:4].upper()}",
        user_name=escalation.user_name,
        user_email=escalation.user_email,
        issue_description=escalation.issue_description,
        priority=escalation.priority,
        status="Open",
        created_at=datetime.now().isoformat()
    )
    db.add(db_esc)
    db.commit()
    db.refresh(db_esc)
    return db_esc

def get_escalations(db: Session, limit: int = 10):
    return db.query(models.Escalation).order_by(models.Escalation.created_at.desc()).limit(limit).all()

# --- FAQ CRUD ---
def get_faqs(db: Session):
    return db.query(models.FAQ).all()

# --- Dashboard Stats ---
def get_dashboard_stats(db: Session):
    total_orders = db.query(models.Order).count()
    total_products = db.query(models.Product).count()
    total_refunds = db.query(models.Refund).count()
    active_escalations = db.query(models.Escalation).filter(models.Escalation.status != "Resolved").count()
    
    # Calculate order statuses
    delivered_orders = db.query(models.Order).filter(models.Order.status == "Delivered").count()
    shipped_orders = db.query(models.Order).filter(models.Order.status == "Shipped").count()
    processing_orders = db.query(models.Order).filter(models.Order.status == "Processing").count()
    
    # Low stock products count
    low_stock = db.query(models.Product).filter(models.Product.stock <= 10).count()
    
    # Combined recent activities for feed
    activities = []
    
    # Fetch recent orders
    recent_orders = db.query(models.Order).order_by(models.Order.id.desc()).limit(3).all()
    for o in recent_orders:
        activities.append({
            "type": "order",
            "title": f"Order {o.id} Created",
            "desc": f"Amount: ${o.total_amount:.2f} | Status: {o.status}",
            "time": "Just now" if o.status == "Processing" else "Recent"
        })
        
    # Fetch recent escalations
    recent_esc = db.query(models.Escalation).order_by(models.Escalation.created_at.desc()).limit(3).all()
    for e in recent_esc:
        activities.append({
            "type": "escalation",
            "title": f"Escalation {e.id} Opened",
            "desc": f"Priority: {e.priority} | User: {e.user_name}",
            "time": e.created_at
        })
        
    # Fetch recent refunds
    recent_refunds = db.query(models.Refund).order_by(models.Refund.id.desc()).limit(3).all()
    for r in recent_refunds:
        activities.append({
            "type": "refund",
            "title": f"Refund {r.id} Processed",
            "desc": f"Amount: ${r.amount_refunded:.2f} | Status: {r.status}",
            "time": "Updated"
        })

    return {
        "metrics": {
            "total_orders": total_orders,
            "total_products": total_products,
            "total_refunds": total_refunds,
            "active_escalations": active_escalations,
            "delivered_orders": delivered_orders,
            "shipped_orders": shipped_orders,
            "processing_orders": processing_orders,
            "low_stock_products": low_stock
        },
        "recent_activities": activities
    }
