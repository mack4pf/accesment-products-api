import sys
import os

# Ensure the current directory is in sys.path
sys.path.append(os.getcwd())

try:
    from app.core.database import engine, Base
    from app.models import Product, Order, OrderItem
    
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")
except Exception as e:
    print(f"Error occurred: {e}")
    sys.exit(1)
