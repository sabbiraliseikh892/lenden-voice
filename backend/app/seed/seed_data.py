from app.core.database import sessionLocal
from app.models import Product

print("Seed data module loaded")
PRODUCTS = [
    {
        "name": "Rice",
        "category": "Groceries",
        "unit": "Packet",
        "current_stock": 40,
        "minimum_stock": 10,
        "purchase_price": 45,
        "selling_price": 55,
    },
    {
        "name": "Cooking Oil",
        "category": "Groceries",
        "unit": "Bottle",
        "current_stock": 25,
        "minimum_stock": 8,
        "purchase_price": 120,
        "selling_price": 145,
    },
    {
        "name": "Detergent",
        "category": "Household",
        "unit": "Packet",
        "current_stock": 12,
        "minimum_stock": 5,
        "purchase_price": 35,
        "selling_price": 45,
    },
    {
        "name": "Sugar",
        "category": "Groceries",
        "unit": "Packet",
        "current_stock": 35,
        "minimum_stock": 10,
        "purchase_price": 40,
        "selling_price": 50,
    },
    {
        "name": "Biscuits",
        "category": "Snacks",
        "unit": "Packet",
        "current_stock": 20,
        "minimum_stock": 8,
        "purchase_price": 10,
        "selling_price": 15,
    },
]


def seed_products():
    db = sessionLocal()

    try:
        existing_products = db.query(Product).count()

        if existing_products > 0:
            print("Products already exist. Seed operation skipped.")
            return

        products = [
            Product(**product_data)
            for product_data in PRODUCTS
        ]

        db.add_all(products)
        db.commit()

        print(f"Successfully inserted {len(products)} products.")

    except Exception as error:
        db.rollback()
        print(f"Seed failed: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    print("Starting product seeding...")
    seed_products()