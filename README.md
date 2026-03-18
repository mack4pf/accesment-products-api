# Product Order API (Technical Assessment)

A production-grade RESTful API built with FastAPI and SQLAlchemy for managing a product catalog and processing orders with robust stock protection.

## 🚀 Tech Stack Choices
- **FastAPI**: Chosen for its high performance, native `async/await` support, and automatic OpenAPI (Swagger) generation.
- **SQLAlchemy 2.0**: The industry-standard ORM for Python, providing robust transaction management similar to Entity Framework Core in .NET.
- **Pydantic 2.5**: Handles all data validation and type safety, ensuring only clean and validated data enters our system.
- **SQLite**: Used for easy local setup, configured with **WAL mode** and **Busy Timeouts** to handle concurrent operations effectively.

## 🏗️ How I Built This (Architecture & Design)
I used a **Clean Layered Architecture** to ensure the code is scalable and maintainable:
1. **API Layer (`app/api/`)**: Handles HTTP requests and response formatting.
2. **Service Layer (`app/services/`)**: Contains the core business logic, including the critical **order processing** and **stock validation**.
3. **Repository Layer (`app/repositories/`)**: Abstracted data access to keep the database logic separate from business rules.
4. **Model/Schema Layer**: Separation of database entities (Models) and data transfer objects (Pydantic Schemas).

### 🛡️ Stock Protection (Preventing Overselling)
This was the most critical requirement. I solved this by using **Database Transactions and Row-Level Locking**:
- Every order is atomic; if any part fails, the whole transaction rolls back.
- I use `with_for_update()` during stock checks to lock product rows, ensuring that if two customers buy the last item simultaneously, only one succeeds and the other receives a "400 Bad Request" (Insufficient Stock).

## 📝 Assumptions
- **Local Dev vs Prod**: I used SQLite for this assessment for zero-config setup, but the code is architected to switch to PostgreSQL or MSSQL easily.
- **Currency**: Product prices are stored as floats for simplicity in this assessment, though `Decimal` would be preferred for high-precision financial systems.
- **Security**: CORS is enabled for all origins (`*`) to facilitate easy testing of the API.

## 🛠️ Setup Instructions
1. **Create Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows: .\venv\Scripts\activate
   ```
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Initialize Database**:
   ```bash
   python create_db.py
   ```
4. **Run Server**:
   ```bash
   uvicorn app.main:app --reload
   ```
   *Access Swagger Docs at [http://localhost:8000/docs](http://localhost:8000/docs)*

## 🧪 Important: Concurrency Testing
I have included a dedicated script to prove the stock protection works. To run it:
```bash
python tests/concurrency_test.py
```
This script simulates 10 users buying the same item at the same time. **Verification**: Only 1 user will succeed, proving overselling is impossible.
