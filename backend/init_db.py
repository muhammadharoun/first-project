"""Initialize database tables"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))

from database import Base, engine
from models.user import User, PaymentMethod
from models.order import Order, OrderItem
from models.driver import Driver, DriverLocation
from models.restaurant import Restaurant, MenuItem

print("Creating all database tables...")
Base.metadata.create_all(bind=engine)
print("✅ Database tables created successfully!")
