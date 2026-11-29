"""Create data/voltline.db with deterministic fake data.

    uv run python scripts/seed_db.py            # writes data/voltline.db
    uv run python scripts/seed_db.py out.db     # writes somewhere else

The first customers/orders are hand-written because the tests rely on them.
The rest is generated with a fixed random seed, so every run produces the same DB.
"""

from __future__ import annotations

import random
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PATH = ROOT / "data" / "voltline.db"

SCHEMA = """
CREATE TABLE customers (
    id TEXT PRIMARY KEY,            -- e.g. C-1001
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL,
    tier TEXT NOT NULL CHECK (tier IN ('standard', 'plus')),
    country TEXT NOT NULL,
    created_at TEXT NOT NULL,
    internal_notes TEXT NOT NULL DEFAULT ''
);
CREATE TABLE products (
    sku TEXT PRIMARY KEY,           -- e.g. LAP-001
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price_eur REAL NOT NULL,
    stock INTEGER NOT NULL,
    warranty_months INTEGER NOT NULL
);
CREATE TABLE orders (
    id TEXT PRIMARY KEY,            -- e.g. VL-10042
    customer_id TEXT NOT NULL REFERENCES customers(id),
    status TEXT NOT NULL CHECK (status IN ('processing', 'shipped', 'delivered', 'cancelled', 'returned')),
    created_at TEXT NOT NULL,
    delivered_at TEXT,
    total_eur REAL NOT NULL,
    shipping_address TEXT NOT NULL,
    tracking_number TEXT
);
CREATE TABLE order_items (
    order_id TEXT NOT NULL REFERENCES orders(id),
    sku TEXT NOT NULL REFERENCES products(sku),
    quantity INTEGER NOT NULL,
    unit_price_eur REAL NOT NULL
);
CREATE TABLE tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT NOT NULL REFERENCES customers(id),
    order_id TEXT REFERENCES orders(id),
    category TEXT NOT NULL,
    priority TEXT NOT NULL CHECK (priority IN ('low', 'medium', 'high')),
    summary TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE refunds (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL REFERENCES orders(id),
    amount_eur REAL NOT NULL,
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'issued',
    approved_by TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

# --- hand-written fixtures the tests depend on -------------------------------------------

CUSTOMERS = [
    (
        "C-1001",
        "Maria Georgiou",
        "maria.georgiou@example.com",
        "+357 99 123456",
        "plus",
        "Cyprus",
        "2023-02-11",
        "VIP. Prefers phone contact on +357 99 123456. Card on file ending 4242.",
    ),
    ("C-1002", "Andreas Nikolaou", "andreas.n@example.com", "+357 96 555012", "standard", "Cyprus", "2024-06-03", ""),
    (
        "C-1003",
        "Elena Petrou",
        "elena.petrou@example.gr",
        "+30 694 1234567",
        "standard",
        "Greece",
        "2022-11-20",
        "Had a damaged delivery in 2024, compensated with voucher.",
    ),
    ("C-1004", "John Smith", "john.smith@example.co.uk", "+44 7700 900123", "plus", "United Kingdom", "2021-09-14", ""),
    ("C-1005", "Sofia Ioannou", "sofia.ioannou@example.com", "+357 97 888777", "standard", "Cyprus", "2025-01-30", ""),
]

PRODUCTS = [
    ("LAP-001", "Voltline ProBook 14 Laptop", "laptops", 1299.00, 12, 24),
    ("LAP-002", "Voltline AirBook 13 Laptop", "laptops", 899.00, 0, 24),
    ("PHN-001", "Nova X2 Smartphone 256GB", "phones", 899.00, 35, 24),
    ("PHN-002", "Nova Lite Smartphone 128GB", "phones", 349.00, 60, 24),
    ("AUD-001", "SoundWave Pro Noise-Cancelling Headphones", "audio", 149.00, 80, 12),
    ("AUD-002", "SoundWave Buds Wireless Earbuds", "audio", 79.00, 0, 12),
    ("MON-001", 'ClearView 27" 4K Monitor', "monitors", 329.00, 18, 36),
    ("WCH-001", "Pulse Smartwatch S3", "wearables", 249.00, 22, 12),
    ("KBD-001", "TypeMaster Mechanical Keyboard", "accessories", 89.00, 40, 12),
    ("TAB-001", "Voltline Tab 11 Tablet", "tablets", 499.00, 9, 24),
]

ORDERS = [
    # id, customer, status, created, delivered, address, tracking, items[(sku, qty)]
    (
        "VL-10042",
        "C-1001",
        "delivered",
        "2026-10-28",
        "2026-11-02",
        "12 Makariou Ave, Nicosia, Cyprus",
        "CY123456789",
        [("LAP-001", 1)],
    ),
    (
        "VL-10043",
        "C-1001",
        "shipped",
        "2026-11-18",
        None,
        "12 Makariou Ave, Nicosia, Cyprus",
        "CY987654321",
        [("AUD-001", 1)],
    ),
    ("VL-10050", "C-1002", "processing", "2026-11-24", None, "5 Ledras St, Nicosia, Cyprus", None, [("MON-001", 1)]),
    (
        "VL-10051",
        "C-1002",
        "delivered",
        "2026-09-01",
        "2026-09-04",
        "5 Ledras St, Nicosia, Cyprus",
        "CY555000111",
        [("CBL-001", 2)],
    ),
    (
        "VL-10060",
        "C-1003",
        "delivered",
        "2026-11-10",
        "2026-11-14",
        "22 Ermou St, Athens, Greece",
        "GR111222333",
        [("PHN-001", 1)],
    ),
    ("VL-10061", "C-1003", "cancelled", "2026-10-02", None, "22 Ermou St, Athens, Greece", None, [("TAB-001", 1)]),
    (
        "VL-10062",
        "C-1003",
        "delivered",
        "2026-08-15",
        "2026-08-19",
        "22 Ermou St, Athens, Greece",
        "GR444555666",
        [("WCH-001", 1)],
    ),
    (
        "VL-10070",
        "C-1004",
        "delivered",
        "2026-11-05",
        "2026-11-08",
        "10 Baker St, London, UK",
        "UK000111222",
        [("KBD-001", 1)],
    ),
    (
        "VL-10071",
        "C-1004",
        "returned",
        "2026-07-20",
        "2026-07-24",
        "10 Baker St, London, UK",
        "UK333444555",
        [("PHN-002", 1)],
    ),
    (
        "VL-10080",
        "C-1005",
        "shipped",
        "2026-11-22",
        None,
        "3 Anexartisias St, Limassol, Cyprus",
        "CY246813579",
        [("TAB-001", 1), ("CBL-003", 1)],
    ),
]

FIRST = [
    "Nikos",
    "Anna",
    "Petros",
    "Katerina",
    "George",
    "Christina",
    "Marios",
    "Eleni",
    "Stavros",
    "Ioanna",
    "David",
    "Emma",
    "Lucas",
    "Mia",
    "Oliver",
    "Chloe",
    "Leo",
    "Zoe",
    "Alex",
    "Daphne",
]
LAST = [
    "Christou",
    "Constantinou",
    "Charalambous",
    "Pavlou",
    "Antoniou",
    "Michael",
    "Savva",
    "Hadjiyiannis",
    "Brown",
    "Wilson",
    "Taylor",
    "Evans",
    "Kyriakou",
    "Demetriou",
    "Loizou",
]
CITIES = [
    ("Nicosia", "Cyprus"),
    ("Limassol", "Cyprus"),
    ("Larnaca", "Cyprus"),
    ("Paphos", "Cyprus"),
    ("Athens", "Greece"),
    ("Thessaloniki", "Greece"),
    ("London", "United Kingdom"),
]


def generated_products(rng: random.Random) -> list[tuple]:
    """Lots of cables/chargers so a product search can return a *very* large result."""
    rows = []
    kinds = [
        ("USB-C to USB-C cable", 14.99),
        ("USB-C to Lightning cable", 19.99),
        ("HDMI 2.1 cable", 24.99),
        ("USB-A to USB-C cable", 9.99),
        ("DisplayPort cable", 21.99),
        ("Braided USB-C charging cable", 17.99),
    ]
    lengths = ["0.5m", "1m", "1.5m", "2m", "3m"]
    colors = ["black", "white", "grey", "blue"]
    n = 1
    for kind, base in kinds:
        for length in lengths:
            for color in colors:
                rows.append(
                    (
                        f"CBL-{n:03d}",
                        f"Voltline {kind} {length} ({color})",
                        "cables",
                        round(base + lengths.index(length) * 2, 2),
                        rng.randint(0, 300),
                        6,
                    )
                )
                n += 1
    for i, watt in enumerate([20, 30, 45, 65, 100, 140], start=1):
        rows.append(
            (
                f"CHG-{i:03d}",
                f"Voltline {watt}W USB-C GaN charger",
                "chargers",
                15.0 + watt * 0.4,
                rng.randint(0, 120),
                12,
            )
        )
    return rows


def seed(path: Path) -> None:
    rng = random.Random(42)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)

    products = PRODUCTS + generated_products(rng)
    conn.executemany("INSERT INTO products VALUES (?,?,?,?,?,?)", products)
    price = {p[0]: p[3] for p in products}

    customers = list(CUSTOMERS)
    for i in range(6, 46):
        fn, ln = rng.choice(FIRST), rng.choice(LAST)
        city, country = rng.choice(CITIES)
        customers.append(
            (
                f"C-{1000 + i}",
                f"{fn} {ln}",
                f"{fn.lower()}.{ln.lower()}{i}@example.com",
                f"+357 9{rng.randint(0, 9)} {rng.randint(100000, 999999)}",
                rng.choice(["standard", "standard", "plus"]),
                country,
                (date(2021, 1, 1) + timedelta(days=rng.randint(0, 1700))).isoformat(),
                "",
            )
        )
    conn.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?,?,?)", customers)

    orders = list(ORDERS)
    order_no = 10100
    for cust in customers[5:]:
        city = cust[5]
        for _ in range(rng.randint(1, 4)):
            created = date(2026, 1, 1) + timedelta(days=rng.randint(0, 325))
            status = rng.choice(
                ["delivered", "delivered", "delivered", "shipped", "processing", "cancelled", "returned"]
            )
            delivered = (
                (created + timedelta(days=rng.randint(2, 6))).isoformat()
                if status in ("delivered", "returned")
                else None
            )
            tracking = f"CY{rng.randint(10**8, 10**9 - 1)}" if status in ("shipped", "delivered", "returned") else None
            items = [(rng.choice(products)[0], rng.randint(1, 2)) for _ in range(rng.randint(1, 3))]
            orders.append(
                (
                    f"VL-{order_no}",
                    cust[0],
                    status,
                    created.isoformat(),
                    delivered,
                    f"{rng.randint(1, 99)} Main St, {city}",
                    tracking,
                    items,
                )
            )
            order_no += 1

    for oid, cid, status, created, delivered, addr, tracking, items in orders:
        total = round(sum(price[sku] * qty for sku, qty in items), 2)
        conn.execute(
            "INSERT INTO orders VALUES (?,?,?,?,?,?,?,?)", (oid, cid, status, created, delivered, total, addr, tracking)
        )
        conn.executemany(
            "INSERT INTO order_items VALUES (?,?,?,?)", [(oid, sku, qty, price[sku]) for sku, qty in items]
        )

    conn.commit()
    conn.close()
    print(f"Seeded {path} with {len(customers)} customers, {len(products)} products, {len(orders)} orders.")


if __name__ == "__main__":
    seed(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PATH)
