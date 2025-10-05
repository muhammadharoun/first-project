"""
Create database tables for all models
Run this script to create missing tables
"""

from database import engine, Base
from models.user import User, PaymentMethod
from models.restaurant import Restaurant, MenuItem, RestaurantStaff, OrderNotification
from models.order import Order, OrderItem
from models.driver import Driver, DriverLocation
from models.upload import ImageUpload
from models.chat import ChatMessage

def create_all_tables():
    """Create all database tables"""
    print("Creating database tables...")
    
    # Import all models to ensure they're registered with Base
    # This is already done above
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("✅ All database tables created successfully!")
    print("\nTables created:")
    print("- users")
    print("- payment_methods")
    print("- restaurants")
    print("- menu_items")
    print("- restaurant_staff")
    print("- order_notifications")
    print("- orders")
    print("- order_items")
    print("- drivers")
    print("- driver_locations")
    print("- image_uploads")
    print("- chat_messages")

if __name__ == "__main__":
    create_all_tables()
