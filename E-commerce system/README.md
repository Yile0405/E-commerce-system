## E-commerce System (Python) 

Course project: E-COMMERCE SYSTEM

This project implements the required WELCOME MENU and STORE MENU, user system, product catalog, cart, checkout, and order history.


## How to run
1) Make sure you have Python 3 installed  
2) In the project folder, run:

```bash
python main.py
```

## Features implemented (Core)
- User registration (unique username, password length >= 6)
- User login (only authenticated users can access store features)
- Product catalog:
  - List all products
  - Search products by name (case-insensitive)
  - View product details
  - Stock validation (cannot add more than available stock)
- Cart system (per user):
  - Add items
  - Change quantity / remove items
  - View cart with subtotals and total
- Checkout:
  - Re-validates stock for all cart items
  - Deducts stock
  - Creates an order record with order ID + timestamp
  - Clears the cart after successful checkout
  - Exports a receipt text file in `receipts/`
- Order history (per user)

- Password hashing using `hashlib` with a random salt (users.json does not store plain passwords)
- Admin mode to add or update products (create a username starting with `admin_`)


## Data storage (JSON)
All data is stored in `data/`:
- `users.json`: list of users (username, password_hash, salt, is_admin)
- `products.json`: list of products (product_id, name, price, stock, description)
- `carts.json`: map of username -> cart dict(product_id -> qty)
- `orders.json`: list of orders (order_id, username, items, total, timestamp)

Receipts are exported to `receipts/` as `O0001.txt`, `O0002.txt`, ...

