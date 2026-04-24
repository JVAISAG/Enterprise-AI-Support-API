import asyncio
from app.db.vector_store import vector_store

async def seed():
    print("Seeding sample policy data into ChromaDB...")
    
    policies = [
        "Company employees are eligible for 20 days of paid time off (PTO) per year, accrued monthly.",
        "The password reset policy requires passwords to be at least 12 characters long, containing a mix of letters, numbers, and symbols.",
        "Remote work is permitted for up to 3 days per week with prior approval from the department manager.",
        "Health insurance benefits include dental, vision, and mental health coverage starting from the first day of employment.",
        "The expense reimbursement policy requires all receipts to be submitted within 30 days of the purchase date."
    ]
    
    metadatas = [
        {"category": "HR", "topic": "PTO"},
        {"category": "IT", "topic": "Security"},
        {"category": "HR", "topic": "Remote Work"},
        {"category": "Benefits", "topic": "Health"},
        {"category": "Finance", "topic": "Expenses"}
    ]
    
    await vector_store.add_documents(policies, metadatas)
    print("Seeding complete.")

if __name__ == "__main__":
    asyncio.run(seed())
