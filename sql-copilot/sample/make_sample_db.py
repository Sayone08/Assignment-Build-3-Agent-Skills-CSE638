#!/usr/bin/env python3
"""Create shop.db with synthetic test data (no real people or companies)."""
import random
import sqlite3
from pathlib import Path

target = Path(__file__).with_name("shop.db")
if target.exists():
    raise SystemExit(f"{target.name} already exists; nothing changed.")

random.seed(7)
db = sqlite3.connect(target)
db.executescript("""
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT NOT NULL);
CREATE TABLE products (product_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                       category TEXT NOT NULL, price_bdt REAL NOT NULL);
CREATE TABLE orders (order_id INTEGER PRIMARY KEY,
                     customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
                     order_date TEXT NOT NULL);
CREATE TABLE order_items (order_id INTEGER NOT NULL REFERENCES orders(order_id),
                          product_id INTEGER NOT NULL REFERENCES products(product_id),
                          quantity INTEGER NOT NULL);
""")
cities = ["Dhaka", "Chattogram", "Sylhet", "Rajshahi", "Khulna"]
for i in range(1, 41):
    db.execute("INSERT INTO customers VALUES (?,?,?)", (i, f"Customer {i:02d}", random.choice(cities)))
products = [("Notebook", "Stationery", 80), ("Pen Set", "Stationery", 150),
            ("USB Drive", "Electronics", 650), ("Mouse", "Electronics", 550),
            ("Keyboard", "Electronics", 1200), ("Headphones", "Electronics", 1800),
            ("Water Bottle", "Home", 300), ("Desk Lamp", "Home", 950)]
for i, row in enumerate(products, 1):
    db.execute("INSERT INTO products VALUES (?,?,?,?)", (i, *row))
for order_id in range(1, 201):
    date = f"2026-{random.randint(1, 11):02d}-{random.randint(1, 28):02d}"
    db.execute("INSERT INTO orders VALUES (?,?,?)", (order_id, random.randint(1, 40), date))
    for product_id in random.sample(range(1, 9), random.randint(1, 3)):
        db.execute("INSERT INTO order_items VALUES (?,?,?)", (order_id, product_id, random.randint(1, 5)))
db.commit()
db.close()
print(f"Created {target.name}")
