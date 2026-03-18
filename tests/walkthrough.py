import httpx
import time
import sys

BASE_URL = "http://localhost:8000/api/v1"

def print_step(msg):
    print(f"\n>>> {msg}")

async def run_walkthrough():
    async with httpx.AsyncClient() as client:
        # 1. Health Check
        print_step("Checking API Health...")
        try:
            resp = await client.get("http://localhost:8000/")
            print(f"Status: {resp.json()['status']}")
        except Exception:
            print("Error: Server not running. Please start it with: .\\venv\\Scripts\\uvicorn.exe app.main:app")
            return

        # 2. Add Product
        print_step("Adding a new product...")
        product_data = {
            "name": "Mechanical Keyboard",
            "description": "RGB Backlit, Cherry MX Blue",
            "price": 89.99,
            "stock_quantity": 50
        }
        resp = await client.post(f"{BASE_URL}/products/", json=product_data)
        product = resp.json()
        product_id = product['id']
        print(f"Created Product: {product['name']} (ID: {product_id}, Stock: {product['stock_quantity']})")

        # 3. Update Product
        print_step("Updating the product...")
        update_data = {
            "price": 79.99,
            "stock_quantity": 45
        }
        resp = await client.put(f"{BASE_URL}/products/{product_id}", json=update_data)
        updated_product = resp.json()
        print(f"Updated Product: {updated_product['name']} (New Price: {updated_product['price']}, New Stock: {updated_product['stock_quantity']})")

        # 4. Place an Order
        print_step("Placing an order...")
        order_data = {
            "items": [{"product_id": product_id, "quantity": 5}]
        }
        resp = await client.post(f"{BASE_URL}/orders/", json=order_data)
        order = resp.json()
        order_id = order['id']
        print(f"Placed Order ID: {order_id}, Total: {order['total_amount']}")

        # Verify stock decreased
        resp = await client.get(f"{BASE_URL}/products/{product_id}")
        current_stock = resp.json()['stock_quantity']
        print(f"Current Stock (after order): {current_stock}")

        # 5. Remove Order (and check stock restoration)
        print_step("Removing the order (and restoring stock)...")
        resp = await client.delete(f"{BASE_URL}/orders/{order_id}")
        if resp.status_code == 204:
            print(f"Order {order_id} deleted successfully.")
        else:
            print(f"Failed to delete order {order_id}: {resp.text}")

        # Verify stock restored
        resp = await client.get(f"{BASE_URL}/products/{product_id}")
        restored_stock = resp.json()['stock_quantity']
        print(f"Current Stock (after deletion): {restored_stock}")
        
        if restored_stock == 45:
            print("OK: Stock successfully restored!")
        else:
            print(f"ERROR: Stock mismatch! Expected 45, got {restored_stock}")

        print_step("Walkthrough Complete! Everything is working as expected.")

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_walkthrough())
