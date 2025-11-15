import os
import random
import time
from datetime import datetime

import psycopg2
from psycopg2.extras import execute_values
from faker import Faker
from dotenv import load_dotenv

import sys
print(f"🧭 Running script from: {os.path.abspath(__file__)}")
print(f"🪄 Python executable: {sys.executable}")

# Import centralized logger for consistent logging across the project
from logger import get_logger
log = get_logger(__name__)

#---------------------------------------------
# Load environment variables from .env file
# (keeps credentials out of the code)
#---------------------------------------------
load_dotenv()

DB_CONNECT = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT", 5432),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
}

fake = Faker()

#---------------------------------------------
# Target volume / Amount of data to simulate real business
#---------------------------------------------
Num_Stores = 4          # Stores: 3-5 
Num_Menu_Items = 25     # Menu_Items: 20-30 
Num_Ingredients = 45    # Ingredients: 40-50 
Num_Customers = 4000    # Customers: 1,000+ 
Num_Orders = 8000       # Orders: 5000+
Order_Items = 3      # Order_Items: ~15,000+ (avg. 3 items per order)

# Create postgreSQL connection using credentials from .env.
def get_connection():
    return psycopg2.connect(**DB_CONNECT) 

#----------------------------------------------STORES-----------------------------------------------
def create_stores(cur):
    """Generate and insert fake store locations."""
    stores = []
    for _ in range(Num_Stores):
        address = fake.street_address()
        city = fake.city()
        phone = fake.unique.phone_number()
        opened_at = fake.date_time_between(start_date="-4y", end_date="now")
        stores.append((address, city, phone, opened_at))

    query = """
        INSERT INTO Stores (address, city, phone_number, opened_at)
        VALUES %s
        RETURNING store_id;
    """
    execute_values(cur, query, stores)
    store_ids = [row[0] for row in cur.fetchall()]
    log.info(f"Inserted {len(store_ids)} stores")
    return store_ids

#---------------------------------------------------CREATE INGREDIENTS---------------------------------------------------
def create_ingredients(cur):
    """Create fake ingredients with random stock and units."""
    units = ["kg", "g", "liters", "ml", "units"]
    ingredients = []

    for _ in range(Num_Ingredients):
        name = fake.unique.word().title() + " " + random.choice(
            ["Cheese", "Sauce", "Topping", "Base", "Herb"]
        )
        stock_quantity = round(random.uniform(10, 500), 2)
        unit = random.choice(units)
        ingredients.append((name, stock_quantity, unit))

    query = """
        INSERT INTO Ingredients (name, stock_quantity, unit)
        VALUES %s
        RETURNING ingredient_id;
    """
    execute_values(cur, query, ingredients)
    ingredient_ids = [row[0] for row in cur.fetchall()]
    log.info(f"Inserted {len(ingredient_ids)} ingredients")
    return ingredient_ids

# --------------------------------------------Menu_Items-------------------------------------------------------------
def create_menu_items(cur):
    """Generate menu items (pizzas, drinks, sides, desserts) with prices."""
    categories = ["Pizza", "Drink", "Side", "Dessert"]
    pizza_sizes = ["Small", "Medium", "Large"]
    drink_sizes = ["330ml", "500ml", "1L"]
    side_sizes = ["Portion"]

    menu_items = []

    for _ in range(Num_Menu_Items):
        category = random.choice(categories)

        # ---------- PIZZA ----------
        if category == "Pizza":
            size = random.choice(pizza_sizes)
            base_name = random.choice(
                ["Margherita", "Pepperoni", "BBQ Chicken", "Veggie", "Hawaiian", "Meat Feast"]
            )
            name = f"{size} {base_name}"
            price = round(random.uniform(7, 18), 2)

        # ---------- DRINK ----------
        elif category == "Drink":
            size = random.choice(drink_sizes)
            base_name = random.choice([
                "Diet Cola", "Coke", "Fanta", "Sprite",
                "Orange Soda", "Lemonade", "Water", "Juice"
            ])
            name = f"{size} {base_name}"
            price = round(random.uniform(1.5, 4.5), 2)

        # ---------- SIDE ----------
        elif category == "Side":
            size = random.choice(side_sizes)
            base_name = random.choice([
                "Fries", "Garlic Bread", "Chicken Wings",
                "Onion Rings", "Potato Wedges", "Mozzarella Sticks"
            ])
            name = base_name  # size stored in DB only
            price = round(random.uniform(3, 8), 2)

        # ---------- DESSERT ----------
        else:
            dessert_types = {
                "Cheesecake": ["Slice", "Whole"],
                "Ice Cream": ["Single Scoop", "Double Scoop", "Tub"],
                "Cookies": ["Piece", "Box", "Pack"],
                "Brownie": ["Piece", "Box", "Pack"],
                "Mousse": [None],      # no explicit size on menu
                "Tart": ["Single"],
            }

            base_dessert, possible_sizes = random.choice(list(dessert_types.items()))
            chosen_size = random.choice(possible_sizes)
            flavour = random.choice([
                "Chocolate", "Vanilla", "Strawberry",
                "Caramel", "Lemon", "Raspberry", "Cookie Dough"
            ])

            if chosen_size is None:
                # e.g. "Chocolate Mousse"
                name = f"{flavour} {base_dessert}"
                size = "N/A"
            else:
                # e.g. "Slice Chocolate Cheesecake"
                name = f"{chosen_size} {flavour} {base_dessert}"
                size = chosen_size

            price = round(random.uniform(3, 7), 2)

        menu_items.append((name, category, size, price))

    query = """
        INSERT INTO Menu_Items (name, category, size, price)
        VALUES %s
        RETURNING item_id, price;
    """
    execute_values(cur, query, menu_items)
    rows = cur.fetchall()

    item_ids = [row[0] for row in rows]
    item_price_map = {row[0]: row[1] for row in rows}

    log.info(f"Inserted {len(item_ids)} menu items")
    return item_ids, item_price_map

# -------------------------------------------- ITEM_INGREDIENTS (recipes) -------------------------------------------
def create_item_ingredients(cur, item_ids, ingredient_ids):
    """Link menu items to ingredients with required quantities (recipes)."""
    item_ingredients = []

    for item_id in item_ids:
        used_ingredients = random.sample(ingredient_ids, random.randint(4, 8))
        for ingdt_id in used_ingredients:
            quantity = round(random.uniform(0.05, 0.5), 2)
            item_ingredients.append((item_id, ingdt_id, quantity))

    query = """
        INSERT INTO Item_Ingredients (item_id, ingredient_id, quantity_required)
        VALUES %s;
    """
    execute_values(cur, query, item_ingredients)
    log.info(f"Inserted {len(item_ingredients)} item_ingredients rows")

# -------------------------------------------- CUSTOMERS ---------------------------------------------    
def create_customers(cur):
    """Generate fake customers with names, emails, and phone numbers."""
    customers = []

    for _ in range(Num_Customers):
        first = fake.first_name()
        last = fake.last_name()
        email = fake.unique.email()
        phone = fake.unique.phone_number()
        created_at = fake.date_time_between(start_date="-4y", end_date="now")
        customers.append((first, last, email, phone, created_at))

    query = """
        INSERT INTO Customers (first_name, last_name, email, phone_number, created_at)
        VALUES %s
        RETURNING customer_id;
    """
    execute_values(cur, query, customers)
    customer_ids = [r[0] for r in cur.fetchall()]
    log.info(f"Inserted {len(customers)} customers into database")
    return customer_ids


#---------------------------------------------ORDERS AND ORDER ITEMS-----------------------------------------------

def create_orders_and_items(cur, store_ids, customer_ids, item_ids, item_price_map):
    """
    Create fake orders and their associated order items.
    Each order is linked to an existing customer and store.
    """
    orders = []

    # Create order headers
    for _ in range(Num_Orders):
        customer_id = random.choice(customer_ids)
        store_id = random.choice(store_ids)
        order_time = fake.date_time_between(start_date="-4y", end_date="now")
        status = random.choice(["Pending", "In Progress", "Delivered", "Cancelled"])
        orders.append((customer_id, store_id, order_time, 0.00, status))

    # Insert Orders (bulk, no RETURNING)
    order_insert_query = """
        INSERT INTO Orders (customer_id, store_id, order_timestamp, total_amount, status)
        VALUES %s;
    """
    execute_values(cur, order_insert_query, orders)
    log.info(f"Inserted {len(orders)} orders in database")

    # Get all order_ids from DB
    cur.execute("SELECT order_id FROM Orders ORDER BY order_id;")
    order_ids = [row[0] for row in cur.fetchall()]

    items_ordered = []
    total_ordered = {order_id: 0.0 for order_id in order_ids}

    log.info("➡️  Generating items for each order...")

    # Add 2–4 items per order -> avg ≈ 3 items
    for order_id in order_ids:
        num_items = random.randint(2, 4)       # 🔁 change range to control average
        chosen_items = random.choices(item_ids, k=num_items)

        for item_id in chosen_items:
            quantity = random.randint(1, 4)
            price_at_time = float(item_price_map[item_id])
            line_total = price_at_time * quantity
            total_ordered[order_id] += line_total
            items_ordered.append((order_id, item_id, quantity, price_at_time))

    # Insert Order_Items
    order_items_query = """
        INSERT INTO Order_Items (order_id, item_id, quantity, price_at_time_of_order)
        VALUES %s;
    """
    execute_values(cur, order_items_query, items_ordered)

    # Update Orders.total_amount
    update_rows = [(round(total, 2), oid) for oid, total in total_ordered.items()]
    update_query = """
        UPDATE Orders
        SET total_amount = data.total
        FROM (VALUES %s) AS data(total, order_id)
        WHERE Orders.order_id = data.order_id;
    """
    execute_values(cur, update_query, update_rows)

    avg_items = len(items_ordered) / max(len(order_ids), 1)
    log.info(
        f"Inserted {len(order_ids)} orders and {len(items_ordered)} order_items "
        f"(avg ≈ {avg_items:.2f} items per order)"
    )

# --------------------------------------------------
# MAIN 
# --------------------------------------------------

def clear_existing_data(cur):
    """Truncate all tables that depend on each other in the right order."""
    log.warning("Clearing old data before regeneration...")

    truncate_query = """
        TRUNCATE TABLE order_items, orders, customers, item_ingredients,
        menu_items, ingredients, stores
        RESTART IDENTITY CASCADE;
    """
    cur.execute(truncate_query)
    log.info("✅ All existing data cleared and IDs reset.")


def main():
    print(">>> Script started <<<")
    start_time = time.time()   # Start the timer ⏱  
    log.info("Connecting to database...")
    conn = get_connection()
    conn.autocommit = False  

    try:
        with conn.cursor() as cur:
            clear_existing_data(cur)   # 🔥 this ensures fresh data every run
            log.info("Creating Stores...")
            store_ids = create_stores(cur)
            #log.info(f"Inserted {len(store_ids)} stores")

            log.info("Creating Ingredients...")
            ingredient_ids = create_ingredients(cur)
            #log.info(f"Inserted {len(ingredient_ids)} ingredients")

            log.info("Creating Menu Items...")
            item_ids, item_price_map = create_menu_items(cur)
            #log.info(f"Inserted {len(item_ids)} menu items")

            log.info("Linking Item Ingredients (recipes)...")
            create_item_ingredients(cur, item_ids, ingredient_ids)

            log.info("Creating Customers...")
            customer_ids = create_customers(cur)
            #log.info(f"Inserted {len(customer_ids)} customers")

            log.info("Creating Orders and Order Items...")
            create_orders_and_items(cur, store_ids, customer_ids, item_ids, item_price_map)

        conn.commit()
        log.info("✅ All data inserted successfully!")

    except Exception as e:
        conn.rollback()
        log.error(f"❌ Error during population, rolled back: {e}", exc_info=True)
        raise
    finally:
        conn.close()
        log.info("Connection closed.")

        # Stop the timer and log runtime
        end_time = time.time()
        duration = round(end_time - start_time, 2)
        log.info(f"🏁 Script completed in {duration} seconds.")

if __name__ == "__main__":
    main()
