from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import orders, refunds, products, chatbot, dashboard

# Initialize database tables on startup if they don't already exist
# (Though seed.py can be run independently to set up custom data)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Customer Support AI Chatbot API",
    description="A full-featured REST API for order tracking, refund status, product enquiry, and AI chatbot conversations.",
    version="1.0.0"
)

# Configure CORS (Cross-Origin Resource Sharing)
# Allows our React frontend (running on http://localhost:5173 or similar) to call this backend safely
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Modular Routers
app.include_router(orders.router)
app.include_router(refunds.router)
app.include_router(products.router)
app.include_router(chatbot.router)
app.include_router(dashboard.router)

@app.get("/", tags=["General"])
def read_root():
    return {
        "status": "online",
        "service": "AI Customer Support Bot REST API",
        "documentation": "/docs",
        "endpoints": {
            "orders": "/api/orders/{order_id}",
            "refunds": "/api/refunds/{refund_id}",
            "products": "/api/products",
            "chat": "/api/chatbot/chat",
            "escalations": "/api/chatbot/escalations",
            "dashboard": "/api/dashboard/stats"
        }
    }
