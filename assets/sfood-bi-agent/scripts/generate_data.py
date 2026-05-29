"""Generate synthetic S.Food Group data with embedded 12% profit decline signal."""

import csv
import os
import random
from datetime import date, timedelta

random.seed(42)

BASE_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
CSV_DIR = os.path.join(BASE_DIR, "csv")
os.makedirs(CSV_DIR, exist_ok=True)

REGIONS = ["East", "South", "North"]
STORE_TYPES = ["flagship", "standard", "kiosk"]
CITIES = {
    "East": ["Shanghai", "Hangzhou", "Nanjing", "Suzhou"],
    "South": ["Guangzhou", "Shenzhen", "Foshan", "Dongguan"],
    "North": ["Beijing", "Tianjin", "Jinan", "Zhengzhou"],
}

# ── STORES ──────────────────────────────────────────────────────────────────
stores = []
store_ids = []
for i in range(1, 61):
    region = REGIONS[i % 3]
    city = random.choice(CITIES[region])
    prefix = {"East": "SH", "South": "GZ", "North": "BJ"}[region]
    sid = f"{prefix}-{i:03d}"
    store_ids.append(sid)
    stores.append({
        "store_id": sid,
        "name": f"{city} Store {i}",
        "city": city,
        "region": region,
        "type": STORE_TYPES[i % 3],
        "area_sqm": random.randint(80, 500),
        "monthly_rent": random.randint(15000, 80000),
        "opening_date": str(date(2018, 1, 1) + timedelta(days=random.randint(0, 1460))),
        "manager": f"Manager_{i:03d}",
        "status": "active" if i <= 55 else "inactive",
    })

# Mark 8 stores as underperforming (profit decline signal)
UNDERPERFORMING = store_ids[10:18]

def _write_csv(filename, rows):
    path = os.path.join(CSV_DIR, filename)
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"  {filename}: {len(rows)} rows")

_write_csv("stores.csv", stores)

# ── MENU ITEMS ───────────────────────────────────────────────────────────────
categories = ["Appetizer", "Main", "Soup", "Beverage", "Dessert", "Side"]
menu_items = []
for i in range(1, 81):
    cat = categories[i % len(categories)]
    std_cost = round(random.uniform(5, 35), 2)
    std_price = round(std_cost * random.uniform(2.2, 4.0), 2)
    # 5 items have negative margin (cost > price) — the hidden loss
    if i in [12, 25, 37, 48, 63]:
        std_price = round(std_cost * 0.85, 2)
    menu_items.append({
        "item_id": f"M{i:03d}",
        "name": f"Item_{i:03d}_{cat}",
        "category": cat,
        "standard_cost": std_cost,
        "standard_price": std_price,
        "is_new": "yes" if i > 70 else "no",
        "status": "active",
    })

_write_csv("menu_items.csv", menu_items)
item_ids = [m["item_id"] for m in menu_items]
item_map = {m["item_id"]: m for m in menu_items}

# ── DAILY REVENUE ─────────────────────────────────────────────────────────────
start_date = date(2024, 1, 1)
daily_revenue = []
for sid in store_ids:
    multiplier = 0.65 if sid in UNDERPERFORMING else 1.0
    for d in range(365):
        day = start_date + timedelta(days=d)
        # Q4 decline for underperforming stores
        if sid in UNDERPERFORMING and d > 270:
            multiplier = 0.50
        base_rev = random.uniform(8000, 35000) * multiplier
        traffic = int(base_rev / random.uniform(55, 90))
        daily_revenue.append({
            "store_id": sid,
            "date": str(day),
            "revenue": round(base_rev, 2),
            "avg_ticket": round(base_rev / max(traffic, 1), 2),
            "traffic": traffic,
            "delivery_ratio": round(random.uniform(0.15, 0.55), 3),
        })
_write_csv("daily_revenue.csv", daily_revenue)

# ── SALES DETAIL ──────────────────────────────────────────────────────────────
sales_detail = []
for sid in store_ids[:60]:
    n_records = 1400 if sid in UNDERPERFORMING else 1200
    for _ in range(n_records):
        item = random.choice(menu_items)
        day = start_date + timedelta(days=random.randint(0, 364))
        qty = random.randint(1, 20)
        actual_cost = round(item["standard_cost"] * random.uniform(0.9, 1.4), 2)
        sales_detail.append({
            "store_id": sid,
            "date": str(day),
            "item_id": item["item_id"],
            "item_name": item["name"],
            "category": item["category"],
            "quantity": qty,
            "unit_price": item["standard_price"],
            "unit_cost": actual_cost,
            "revenue": round(qty * item["standard_price"], 2),
            "cost": round(qty * actual_cost, 2),
        })
_write_csv("sales_detail.csv", sales_detail)

# ── SUPPLIERS ─────────────────────────────────────────────────────────────────
sup_categories = ["Meat", "Vegetables", "Seafood", "Beverages", "Grains", "Dairy", "Packaging"]
suppliers = []
for i in range(1, 26):
    region = REGIONS[i % 3]
    rating = "A" if i <= 10 else ("B" if i <= 18 else "C")
    # SUP-019 through SUP-022: bad suppliers driving cost spike
    if i in [19, 20, 21, 22]:
        rating = "C"
    suppliers.append({
        "supplier_id": f"SUP-{i:03d}",
        "name": f"Supplier_{i:03d}",
        "category": sup_categories[i % len(sup_categories)],
        "region": region,
        "rating": rating,
        "cooperation_years": random.randint(1, 12),
        "status": "active",
    })
_write_csv("suppliers.csv", suppliers)
sup_ids = [s["supplier_id"] for s in suppliers]

# ── PURCHASE ORDERS ───────────────────────────────────────────────────────────
materials = ["Pork_Belly", "Chicken_Thigh", "Tofu", "Noodles", "Rice", "Bok_Choy", "Shrimp",
             "Soy_Sauce", "Cooking_Oil", "Packaging_Box"]
purchase_orders = []
for _ in range(5112):
    sup_id = random.choice(sup_ids)
    material = random.choice(materials)
    day = start_date + timedelta(days=random.randint(0, 364))
    qty = random.randint(50, 500)
    # Cost spike for bad suppliers (19-22) in Q3/Q4
    base_price = random.uniform(2, 50)
    if sup_id in ["SUP-019", "SUP-020", "SUP-021", "SUP-022"] and day >= date(2024, 7, 1):
        base_price *= random.uniform(1.3, 1.7)
    purchase_orders.append({
        "po_id": f"PO-{len(purchase_orders)+1:05d}",
        "supplier_id": sup_id,
        "material": material,
        "quantity": qty,
        "unit_price": round(base_price, 2),
        "total_amount": round(qty * base_price, 2),
        "destination_store": random.choice(store_ids),
        "order_date": str(day),
        "status": "delivered",
    })
_write_csv("purchase_orders.csv", purchase_orders)

# ── INVENTORY FLOW ────────────────────────────────────────────────────────────
inventory_flow = []
for _ in range(4880):
    sid = random.choice(store_ids)
    material = random.choice(materials)
    day = start_date + timedelta(days=random.randint(0, 364))
    inbound = random.randint(50, 300)
    waste_pct = 0.25 if sid in UNDERPERFORMING else random.uniform(0.02, 0.12)
    waste = int(inbound * waste_pct)
    inventory_flow.append({
        "store_id": sid,
        "material": material,
        "date": str(day),
        "inbound_qty": inbound,
        "outbound_qty": inbound - waste,
        "waste_qty": waste,
        "waste_reason": "spoilage" if waste_pct > 0.15 else "normal",
    })
_write_csv("inventory_flow.csv", inventory_flow)

# ── EMPLOYEES ─────────────────────────────────────────────────────────────────
positions = ["Chef", "Waiter", "Cashier", "Manager", "Delivery", "Cleaner"]
employees = []
exit_reasons = ["resigned", "dismissed", "contract_end"]
for i in range(1, 450):
    sid = random.choice(store_ids)
    pos = random.choice(positions)
    hire_date = date(2021, 1, 1) + timedelta(days=random.randint(0, 1095))
    # High turnover in underperforming stores
    resigned = sid in UNDERPERFORMING and random.random() < 0.45
    employees.append({
        "emp_id": f"E{i:04d}",
        "name": f"Employee_{i:04d}",
        "store_id": sid,
        "position": pos,
        "hire_date": str(hire_date),
        "monthly_salary": random.randint(3500, 12000),
        "status": "resigned" if resigned else "active",
        "performance_score": round(random.uniform(2.0, 3.5) if resigned else random.uniform(3.0, 5.0), 1),
        "exit_reason": random.choice(exit_reasons) if resigned else "",
    })
_write_csv("employees.csv", employees)

# ── CUSTOMER REVIEWS ─────────────────────────────────────────────────────────
platforms = ["Meituan", "Eleme", "Dianping", "WeChat"]
review_texts_bad = [
    "Long wait time, food was cold when it arrived.",
    "Staff seemed untrained and rude.",
    "Quality has dropped significantly this quarter.",
    "Used to love this place but now the food is mediocre.",
]
review_texts_good = [
    "Excellent food and fast service!",
    "Great value for money, highly recommend.",
    "Fresh ingredients and friendly staff.",
    "Will definitely come back again.",
]
customer_reviews = []
for _ in range(7385):
    sid = random.choice(store_ids)
    day = start_date + timedelta(days=random.randint(0, 364))
    is_bad = sid in UNDERPERFORMING and random.random() < 0.6
    rating = round(random.uniform(1.5, 3.0), 1) if is_bad else round(random.uniform(3.5, 5.0), 1)
    customer_reviews.append({
        "review_id": f"R{len(customer_reviews)+1:05d}",
        "store_id": sid,
        "date": str(day),
        "platform": random.choice(platforms),
        "rating": rating,
        "review_text": random.choice(review_texts_bad if is_bad else review_texts_good),
        "item_ordered": random.choice(item_ids),
        "wait_time_min": random.randint(25, 50) if is_bad else random.randint(8, 20),
    })
_write_csv("customer_reviews.csv", customer_reviews)

# ── MARKETING CAMPAIGNS ──────────────────────────────────────────────────────
campaigns = []
for i in range(1, 31):
    start_d = start_date + timedelta(days=random.randint(0, 300))
    campaigns.append({
        "campaign_id": f"MC-{i:03d}",
        "name": f"Campaign_{i:03d}",
        "type": random.choice(["discount", "social_media", "delivery_promo", "loyalty"]),
        "start_date": str(start_d),
        "end_date": str(start_d + timedelta(days=random.randint(7, 30))),
        "spend": round(random.uniform(5000, 100000), 2),
        "target_stores": ";".join(random.sample(store_ids, random.randint(5, 20))),
    })
_write_csv("marketing_campaigns.csv", campaigns)

print("\nAll CSV files generated.")
print(f"Underperforming stores (high turnover + waste + low revenue): {UNDERPERFORMING}")
