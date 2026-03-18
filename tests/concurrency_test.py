import asyncio
import httpx
import time
import sys

BASE_URL = "http://localhost:8000/api/v1"

async def create_test_product():
    """Create a product with limited stock for testing."""
    async with httpx.AsyncClient() as client:
        product_data = {
            "name": "Super Laptop",
            "description": "Exclusive Edition",
            "price": 1000.0,
            "stock_quantity": 1  # Only ONE item available
        }
        print(f"--- Setting up Test Product with 1 item in stock ---")
        response = await client.post(f"{BASE_URL}/products/", json=product_data)
        if response.status_code == 201:
            product = response.json()
            print(f"Created Product ID: {product['id']}")
            return product['id']
        else:
            print(f"Error creating product: {response.text}")
            sys.exit(1)

async def place_order(user_id: int, product_id: int):
    """Attempt to place an order for the product."""
    async with httpx.AsyncClient() as client:
        order_data = {
            "items": [{"product_id": product_id, "quantity": 1}]
        }
        start_time = time.time()
        try:
            response = await client.post(f"{BASE_URL}/orders/", json=order_data, timeout=10.0)
            latency = (time.time() - start_time) * 1000
            if response.status_code == 201:
                print(f"SUCCESS: User {user_id} bought the item! ({latency:.2f}ms)")
                return True
            else:
                error_msg = response.json().get('detail', 'Unknown error')
                print(f"FAILED: User {user_id} got error: {error_msg} ({latency:.2f}ms)")
                return False
        except Exception as e:
            print(f"EXCEPTION: User {user_id} error: {e}")
            return False

async def run_concurrency_test(product_id: int, num_users: int = 10):
    """Simulate multiple users trying to buy the same item at once."""
    print(f"\n--- Starting Concurrency Test: {num_users} users vs 1 item ---")
    
    # Create tasks for all users
    tasks = [place_order(i, product_id) for i in range(1, num_users + 1)]
    
    # Run all tasks simultaneously
    results = await asyncio.gather(*tasks)
    
    success_count = sum(1 for r in results if r)
    print(f"\n--- Final Results ---")
    print(f"Total Successes: {success_count}")
    print(f"Total Failures: {num_users - success_count}")
    
    if success_count == 1:
        print("OK: VERIFIED: Overselling prevented! Only 1 customer succeeded.")
    else:
        print(f"ERROR: FAILED: Overselling detected! {success_count} customers succeeded.")

async def main():
    try:
        # Check if server is up
        async with httpx.AsyncClient() as client:
            await client.get("http://localhost:8000/")
    except Exception:
        print("Error: FastAPI server is not running at http://localhost:8000")
        return

    # 1. Setup
    product_id = await create_test_product()
    
    # 2. Test Concurrency
    await run_concurrency_test(product_id, num_users=10)

if __name__ == "__main__":
    asyncio.run(main())
