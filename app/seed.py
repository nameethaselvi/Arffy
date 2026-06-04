from sqlalchemy.orm import Session
from .database import SessionLocal, engine, Base
from . import models
from datetime import datetime

def seed_db():
    print("Dropping existing tables...")
    Base.metadata.drop_all(bind=engine)
    
    print("Creating new tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        print("Seeding Users...")
        users = [
            models.User(id="USR-101", name="John Doe", email="john.doe@example.com", phone="+1 (555) 019-2834"),
            models.User(id="USR-102", name="Alice Smith", email="alice.smith@example.com", phone="+1 (555) 014-9812"),
            models.User(id="USR-103", name="Michael Chen", email="michael.chen@example.com", phone="+1 (555) 012-3456"),
            models.User(id="USR-104", name="Emily Davis", email="emily.davis@example.com", phone="+1 (555) 017-6543"),
        ]
        db.add_all(users)
        
        print("Seeding Products...")
        products = [
            models.Product(
                id="PROD-001",
                name="QuantumBook Pro 16",
                description="Next-gen workstation laptop with a 16-inch Liquid Retina XDR display, M4 equivalent architecture, 32GB high-speed unified memory, and 1TB NVMe SSD storage.",
                price=1999.99,
                stock=15,
                specifications="Processor: Quantum-X1 Octa-core\nRAM: 32GB LPDDR6\nStorage: 1TB NVMe PCIe 5.0 SSD\nGraphics: Integrated Neural Cores v4\nDisplay: 16.2\" 120Hz Mini-LED (3456 x 2234)",
                warranty_info="2-Year Manufacturer Warranty",
                category="Laptops"
            ),
            models.Product(
                id="PROD-002",
                name="SoundAura Pro ANC Headphones",
                description="Premium wireless over-ear headphones featuring Hybrid Active Noise Cancellation, Smart Spatial Audio, 45-hour playback runtime, and customizable soundstage EQ.",
                price=299.99,
                stock=120,
                specifications="Drivers: 40mm custom dynamic drivers\nANC: Hybrid ANC (4 microphones)\nBattery: 45 Hours (ANC On) / 60 Hours (ANC Off)\nConnectivity: Bluetooth 5.3, Multipoint\nWater Resistance: IPX4",
                warranty_info="1-Year Limited Warranty",
                category="Audio"
            ),
            models.Product(
                id="PROD-003",
                name="FlexiFit Smart Watch v4",
                description="Advanced activity and health tracker featuring a vibrant Always-on AMOLED display, real-time blood oxygen monitoring, multi-sport GPS mapping, and sleep score insights.",
                price=199.99,
                stock=85,
                specifications="Display: 1.43\" Always-on AMOLED\nSensors: Heart Rate, SpO2, Accelerometer, Gyroscope, Altimeter\nBattery Life: Up to 10 days\nGPS: Integrated Dual-Band Multi-GNSS\nWaterproof: 5 ATM (50m)",
                warranty_info="1-Year Warranty & Lifetime Support",
                category="Wearables"
            ),
            models.Product(
                id="PROD-004",
                name="NovaLight Smart Projector",
                description="Compact 4K UHD smart home theater projector running Android TV with built-in Harman Kardon speakers and automatic keystone alignment.",
                price=799.99,
                stock=8,
                specifications="Brightness: 2200 ANSI Lumens\nResolution: True 4K UHD (3840 x 2160)\nOS: Android TV 11.0\nSpeakers: Dual 10W Harman Kardon\nKeystone: Auto Focus & Auto Keystone Correction",
                warranty_info="2-Year Manufacturer Warranty",
                category="Video"
            ),
            models.Product(
                id="PROD-005",
                name="Zenith Mechanical Keyboard",
                description="Ultra-responsive hot-swappable mechanical gaming keyboard featuring premium linear switches, sound dampening foam layers, and double-shot PBT keycaps.",
                price=149.99,
                stock=50,
                specifications="Switch Type: Custom Linear (Lubed)\nLayout: 75% Compact\nKeycaps: Double-shot PBT Cherry profile\nBacklight: South-facing RGB\nConnectivity: Wired USB-C / 2.4GHz Wireless / Bluetooth",
                warranty_info="1-Year Warranty",
                category="Peripherals"
            )
        ]
        db.add_all(products)
        
        print("Seeding Orders...")
        orders = [
            models.Order(
                id="ORD-2026-9872",
                user_id="USR-101",
                product_id="PROD-001",
                status="Delivered",
                delivery_date="2026-05-20",
                shipping_carrier="FedEx",
                tracking_number="TRK9876543210",
                shipping_address="123 Main St, New York, NY 10001",
                total_amount=1999.99
            ),
            models.Order(
                id="ORD-2026-4412",
                user_id="USR-102",
                product_id="PROD-002",
                status="Shipped",
                delivery_date="2026-05-28",
                shipping_carrier="DHL Express",
                tracking_number="TRK1122334455",
                shipping_address="456 Oak Ave, San Francisco, CA 94102",
                total_amount=299.99
            ),
            models.Order(
                id="ORD-2026-1053",
                user_id="USR-103",
                product_id="PROD-003",
                status="Processing",
                delivery_date="2026-05-30",
                shipping_carrier="UPS",
                tracking_number="TRK9988776655",
                shipping_address="789 Pine Rd, Chicago, IL 60614",
                total_amount=199.99
            ),
            models.Order(
                id="ORD-2026-3021",
                user_id="USR-104",
                product_id="PROD-005",
                status="Cancelled",
                delivery_date=None,
                shipping_carrier=None,
                tracking_number=None,
                shipping_address="321 Maple Dr, Seattle, WA 98101",
                total_amount=149.99
            )
        ]
        db.add_all(orders)
        
        print("Seeding Refunds...")
        refunds = [
            models.Refund(
                id="REF-2026-8801",
                order_id="ORD-2026-3021",
                status="Completed",
                progress_percent=100,
                reason="Order was cancelled before shipment",
                expected_completion_date="2026-05-24",
                amount_refunded=149.99
            ),
            models.Refund(
                id="REF-2026-3021",
                order_id="ORD-2026-9872",
                status="Processing",
                progress_percent=50,
                reason="Customer reported laptop headphone port defective. Repair/exchange requested.",
                expected_completion_date="2026-06-03",
                amount_refunded=1999.99
            )
        ]
        db.add_all(refunds)
        
        print("Seeding FAQs...")
        faqs = [
            models.FAQ(
                question="What is your return policy?",
                answer="We offer a 30-day money-back guarantee on all products. Items must be returned in their original packaging and original condition. You can initiate a return directly from your dashboard or by asking this chatbot.",
                category="Refunds"
            ),
            models.FAQ(
                question="How long does shipping take?",
                answer="Standard shipping takes 3-5 business days. Express shipping takes 1-2 business days. Shipping times may vary depending on your location.",
                category="Shipping"
            ),
            models.FAQ(
                question="Do you ship internationally?",
                answer="Yes, we ship to over 100 countries worldwide. International shipping rates and customs fees are calculated at checkout depending on destination.",
                category="Shipping"
            ),
            models.FAQ(
                question="How do I track my order?",
                answer="You can track your order by clicking 'Order Tracking' in the sidebar and typing in your Order ID. Alternatively, simply paste your Order ID (e.g., ORD-2026-9872) directly in the chat, and I will check it for you instantly!",
                category="General"
            ),
            models.FAQ(
                question="What payment methods do you accept?",
                answer="We accept all major credit cards (Visa, MasterCard, American Express), PayPal, Apple Pay, Google Pay, and bank wire transfers.",
                category="General"
            ),
            models.FAQ(
                question="What does the product warranty cover?",
                answer="Our warranties cover manufacturing defects under normal usage. They do not cover accidental damage, liquid exposure, or unauthorized repairs. Check specific product sheets for exact coverage duration (usually 1 to 2 years).",
                category="General"
            )
        ]
        db.add_all(faqs)
        
        print("Seeding Escalations...")
        escalations = [
            models.Escalation(
                id="ESC-2026-A1B2",
                user_name="Sarah Miller",
                user_email="sarah@example.com",
                issue_description="Received the wrong color for the mechanical keyboard. Ordered Zenith RGB but received black basic model.",
                status="Open",
                priority="High",
                created_at="2026-05-25T14:30:00"
            ),
            models.Escalation(
                id="ESC-2026-C3D4",
                user_name="David Jones",
                user_email="david@example.com",
                issue_description="Billing issue: charged twice for the SoundAura Pro headphones. Please refund the duplicate transaction.",
                status="In Progress",
                priority="High",
                created_at="2026-05-26T08:15:00"
            )
        ]
        db.add_all(escalations)
        
        db.commit()
        print("Database successfully seeded!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
