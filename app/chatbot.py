import re
from sqlalchemy.orm import Session
from . import crud, schemas
from typing import List

# Precompile regex patterns for order and refund IDs
ORDER_ID_PATTERN = re.compile(r'\b(ORD-\d{4}-\d{4})\b', re.IGNORECASE)
REFUND_ID_PATTERN = re.compile(r'\b(REF-\d{4}-\d{4})\b', re.IGNORECASE)

def calculate_word_overlap(s1: str, s2: str) -> float:
    """Calculates simple word overlap percentage between two strings."""
    w1 = set(re.findall(r'\w+', s1.lower()))
    w2 = set(re.findall(r'\w+', s2.lower()))
    if not w1 or not w2:
        return 0.0
    intersection = w1.intersection(w2)
    # Return ratio relative to the shorter question/phrase
    return len(intersection) / min(len(w1), len(w2))

def get_chatbot_response(db: Session, message: str, history: List[schemas.ChatMessage] = None) -> schemas.ChatResponse:
    msg_lower = message.lower()
    
    # 1. Check for Order ID pattern
    order_match = ORDER_ID_PATTERN.search(message)
    if order_match:
        order_id = order_match.group(1).upper()
        order = crud.get_order(db, order_id)
        if order:
            reply = (
                f"📊 **Order Status Found!**\n\n"
                f"**Order ID**: `{order.id}`\n"
                f"**Product**: {order.product.name} (${order.product.price})\n"
                f"**Status**: `{order.status}`\n"
                f"**Delivery Date**: {order.delivery_date or 'TBD'}\n"
                f"**Carrier**: {order.shipping_carrier or 'N/A'}\n"
                f"**Tracking Number**: `{order.tracking_number or 'N/A'}`\n"
                f"**Shipping Address**: {order.shipping_address}\n\n"
            )
            if order.status == "Delivered":
                reply += "✅ Your order has been successfully delivered! Let me know if you need help with returns or product details."
            elif order.status == "Shipped":
                reply += "🚚 Your package is currently in transit. You can use the tracking number to follow updates."
            elif order.status == "Processing":
                reply += "⚙️ We are preparing your items. It will be handed over to the carrier shortly."
            else:
                reply += "❌ This order has been cancelled."
                
            return schemas.ChatResponse(
                reply=reply,
                suggested_actions=["Track Order Page", "Refund Policy", "Contact Support"],
                context_type="order",
                extracted_id=order_id
            )
        else:
            return schemas.ChatResponse(
                reply=f"🔍 I searched our database but couldn't find an order with ID `{order_id}`. Please double-check the ID or contact support if you believe this is an error.",
                suggested_actions=["Re-enter Order ID", "Contact Support"],
                context_type="order"
            )

    # 2. Check for Refund ID pattern
    refund_match = REFUND_ID_PATTERN.search(message)
    if refund_match:
        refund_id = refund_match.group(1).upper()
        refund = crud.get_refund(db, refund_id)
        if refund:
            reply = (
                f"💸 **Refund Record Found!**\n\n"
                f"**Refund ID**: `{refund.id}`\n"
                f"**Associated Order**: `{refund.order_id}`\n"
                f"**Refund Status**: `{refund.status}`\n"
                f"**Reason**: {refund.reason}\n"
                f"**Progress**: {refund.progress_percent}%\n"
                f"**Amount Refunded**: ${refund.amount_refunded:.2f}\n"
                f"**Expected Completion**: {refund.expected_completion_date or 'TBD'}\n\n"
            )
            if refund.status == "Completed":
                reply += "✅ The refund is complete! Funds should appear in your account in 3-5 business days."
            elif refund.status == "Processing" or refund.status == "Approved":
                reply += "⏳ The refund is currently being processed by our finance desk."
            else:
                reply += "📝 Refund has been requested and is awaiting staff approval."
                
            return schemas.ChatResponse(
                reply=reply,
                suggested_actions=["Refund Status Page", "Talk to Agent"],
                context_type="refund",
                extracted_id=refund_id
            )
        else:
            return schemas.ChatResponse(
                reply=f"🔍 We couldn't find any refund claim with ID `{refund_id}`. Let me know if you would like me to lookup by your Order ID instead.",
                suggested_actions=["Check Order Instead", "Contact Support"],
                context_type="refund"
            )

    # 3. Check for specific order status enquiry keywords without ID
    if any(k in msg_lower for k in ["order status", "track order", "track package", "where is my order", "delivery update"]):
        return schemas.ChatResponse(
            reply="📦 **Track Your Order**\n\nI can retrieve your live order details instantly! Please provide your **Order ID** (e.g., `ORD-2026-9872`). You can copy-paste it directly into our chat here.",
            suggested_actions=["ORD-2026-9872 (Sample)", "ORD-2026-4412 (Sample)", "Back to Menu"],
            context_type="order"
        )

    # 4. Check for refund status query without ID
    if any(k in msg_lower for k in ["refund status", "check refund", "return status", "my refund"]):
        return schemas.ChatResponse(
            reply="💸 **Track Refund Status**\n\nTo view your refund progress, please enter your **Refund ID** (e.g., `REF-2026-8801`) or the **Order ID** associated with the return. Paste it below to start checking!",
            suggested_actions=["REF-2026-8801 (Sample)", "REF-2026-3021 (Sample)", "Back to Menu"],
            context_type="refund"
        )

    # 5. Product Recommendation & Enquiry
    products = crud.search_products(db)
    matched_product = None
    
    # Check if a product name is explicitly mentioned
    for p in products:
        if p.name.lower() in msg_lower or any(word in msg_lower for word in p.name.lower().split() if len(word) > 4):
            matched_product = p
            break

    if matched_product:
        reply = (
            f"🏷️ **Product Found: {matched_product.name}**\n\n"
            f"**Price**: ${matched_product.price:.2f}\n"
            f"**Stock**: {matched_product.stock} units available ({'In Stock' if matched_product.stock > 10 else 'Low Stock!'})\n"
            f"**Category**: {matched_product.category}\n"
            f"**Warranty**: {matched_product.warranty_info}\n\n"
            f"**Description**: {matched_product.description}\n\n"
            f"🔧 **Specifications**:\n{matched_product.specifications}\n"
        )
        return schemas.ChatResponse(
            reply=reply,
            suggested_actions=[f"Buy {matched_product.name}", "Product Catalogue", "Return Policy"],
            context_type="product",
            extracted_id=matched_product.id
        )

    # General Product keywords
    if any(k in msg_lower for k in ["product", "catalogue", "recommend", "inventory", "stock", "warranty", "buy details"]):
        reply = (
            "🛍️ **Premium Product Catalog**\n\n"
            "We offer top-of-the-line tech devices. Here are our featured products:\n\n"
        )
        for idx, p in enumerate(products, 1):
            reply += f"{idx}. **{p.name}** - ${p.price:.2f} *(In Stock: {p.stock} units)*\n"
        reply += "\nWhich product would you like more details, specifications, or warranty information on?"
        
        return schemas.ChatResponse(
            reply=reply,
            suggested_actions=[p.name for p in products[:3]] + ["Product Enquiry Page"],
            context_type="product"
        )

    # 6. Human Support Escalation
    if any(k in msg_lower for k in ["human", "agent", "support", "person", "escalate", "representative", "staff", "talk to real", "contact human"]):
        return schemas.ChatResponse(
            reply=(
                "🤝 **Connect with a Human Agent**\n\n"
                "I would be glad to escalate your concern to a support agent! "
                "Our dedicated customer desk will review your query and respond via email within 1 business hour.\n\n"
                "To proceed, please click **'Escalate to Human Agent'** to open our direct help desk ticket."
            ),
            suggested_actions=["Escalate to Human Agent", "Back to Menu"],
            escalate=True,
            context_type="escalation"
        )

    # 7. Match FAQs with word overlap
    faqs = crud.get_faqs(db)
    best_faq = None
    highest_score = 0.0
    
    for faq in faqs:
        score = calculate_word_overlap(msg_lower, faq.question)
        if score > highest_score:
            highest_score = score
            best_faq = faq
            
    # If overlap exceeds threshold, return the answer!
    if highest_score > 0.4 and best_faq:
        return schemas.ChatResponse(
            reply=f"💬 **Frequently Asked Question**\n\n**Q: {best_faq.question}**\n\nA: {best_faq.answer}",
            suggested_actions=["Order Tracking", "Refund Status", "Talk to Agent"],
            context_type="faq"
        )

    # 8. Greetings and Default Fallback
    if any(k in msg_lower for k in ["hello", "hi", "hey", "greetings", "good morning", "good afternoon", "who are you"]):
        return schemas.ChatResponse(
            reply=(
                "🤖 **Welcome to Customer Support AI!**\n\n"
                "I am your dedicated digital assistant, here to help you resolve issues instantly! "
                "I can perform live queries in our database to answer your questions.\n\n"
                "**What I can do for you:**\n"
                "1. 📦 **Track Order Status**: Provide your order ID like `ORD-2026-9872`.\n"
                "2. 💸 **Check Refund Progress**: Provide your refund ID like `REF-2026-8801`.\n"
                "3. 🛍️ **Search Product Specs**: Ask about laptops, headphones, projector, etc.\n"
                "4. 💬 **Answer FAQs**: Ask about return policies, shipping durations, and payments.\n"
                "5. 🤝 **Escalate Issue**: Request a human support agent at any time."
            ),
            suggested_actions=["Track Order ORD-2026-9872", "Check Refund REF-2026-8801", "Product Catalogue", "Connect to Human"],
            context_type="general"
        )

    # Default fallback
    return schemas.ChatResponse(
        reply=(
            "🤔 I didn't quite capture that intent. I am trained specifically on our order tracking, refund progress, and product catalog systems.\n\n"
            "You can try:\n"
            "- Pasting your Order ID (e.g., `ORD-2026-9872`)\n"
            "- Asking a FAQ like *'What is your return policy?'*\n"
            "- Requesting human escalation by typing *'talk to agent'*."
        ),
        suggested_actions=["Track Order ORD-2026-9872", "Product Catalogue", "Connect to Human"],
        context_type="general"
    )
