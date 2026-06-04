from pydantic import BaseModel, EmailStr
from typing import List, Optional

# --- User Schemas ---
class UserBase(BaseModel):
    id: str
    name: str
    email: EmailStr
    phone: Optional[str] = None

    class Config:
        from_attributes = True

# --- Product Schemas ---
class ProductBase(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    price: float
    stock: int
    specifications: Optional[str] = None
    warranty_info: Optional[str] = None
    category: Optional[str] = None

    class Config:
        from_attributes = True

# --- Refund Schemas ---
class RefundBase(BaseModel):
    id: str
    order_id: str
    status: str
    progress_percent: int
    reason: str
    expected_completion_date: Optional[str] = None
    amount_refunded: float

    class Config:
        from_attributes = True

# --- Order Schemas ---
class OrderBase(BaseModel):
    id: str
    user_id: str
    product_id: str
    status: str
    delivery_date: Optional[str] = None
    shipping_carrier: Optional[str] = None
    tracking_number: Optional[str] = None
    shipping_address: str
    total_amount: float

    class Config:
        from_attributes = True

class OrderResponse(OrderBase):
    user: UserBase
    product: ProductBase
    refund: Optional[RefundBase] = None

class RefundResponse(RefundBase):
    order: OrderBase

# --- FAQ Schemas ---
class FAQBase(BaseModel):
    id: int
    question: str
    answer: str
    category: Optional[str] = None

    class Config:
        from_attributes = True

# --- Escalation Schemas ---
class EscalationCreate(BaseModel):
    user_name: str
    user_email: EmailStr
    issue_description: str
    priority: Optional[str] = "Medium"

class EscalationResponse(BaseModel):
    id: str
    user_name: str
    user_email: str
    issue_description: str
    status: str
    priority: str
    created_at: str

    class Config:
        from_attributes = True

# --- Chatbot Schemas ---
class ChatMessage(BaseModel):
    sender: str  # 'user' or 'bot'
    text: str
    timestamp: str

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default"
    history: Optional[List[ChatMessage]] = []

class ChatResponse(BaseModel):
    reply: str
    suggested_actions: Optional[List[str]] = []
    escalate: Optional[bool] = False
    context_type: Optional[str] = None  # e.g., 'order', 'refund', 'product', 'faq', 'escalation', 'general'
    extracted_id: Optional[str] = None  # ORD-... or REF-... if any was resolved
