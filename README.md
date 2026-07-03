# Restaurant Ordering & Kitchen System (Django Monolith)

A robust, monolithic web application designed to handle real-time restaurant operations. Built with Python and Django, this system features multi-stage order workflows, recipe-based inventory management, and concurrency safeguards to prevent race conditions during high-volume ordering.

## 🚀 Features

- **Role-Based Access:** Custom user model supporting Waiter, Chef, Cashier, and Manager roles.
- **Waiter Dashboard:** Table-based order submission interface.
- **Live Kitchen Queue:** Real-time-feeling queue for chefs to update dish statuses (`PENDING` → `PREPARING` → `READY` → `SERVED`).
- **Recipe-Driven Inventory:** Raw stock is automatically and precisely deducted based on the specific ingredients mapped to ordered menu items.
- **Cashier Billing:** Processes pending orders and captures tip amounts.
- **Manager Reports:** Automated daily sales reporting, aggregating revenue and tips.
- **Modern UI:** Fully responsive frontend styled with Bootstrap 5.

## 🛠️ Tech Stack

- **Backend:** Python 3, Django (MVT Architecture)
- **Database:** MySQL
- **Frontend:** HTML5, CSS3, Bootstrap 5 (CDN)
- **Concurrency Handling:** Django ORM (`transaction.atomic()`, `select_for_update()`)

## 🏗️ System Architecture & Concurrency

This application is built on the Django **Model-View-Template (MVT)** pattern.

A critical component of this system is the **Service Layer** (`services.py`), which handles the complex business logic of placing an order. Because a single order touches the kitchen queue, raw stock, and billing simultaneously, the system uses strict database locking.

By wrapping the order logic in `transaction.atomic()` and utilizing `select_for_update()` on inventory rows, the system prevents race conditions. If two waiters submit an order for the last available dish at the exact same millisecond, the database safely queues the transactions, preventing inventory from dropping below zero.

## ⚙️ Local Setup & Installation

### Prerequisites

- Python 3.x
- MySQL Server & MySQL Workbench

python -m venv venv

# On Windows:

venv\Scripts\activate

3. Install dependencies
   Bash
   pip install django mysqlclient
4. Database Configuration
   Open MySQL Workbench and create a new schema named restaurant_db.

Update the DATABASES dictionary in config/settings.py with your MySQL USER and PASSWORD. (If your local root user has no password, leave the password string empty "").

5. Run Migrations & Create Superuser
   Bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py createsuperuser
6. Run the Application
   Bash
   python manage.py runserver
   Access the main application hub at: http://127.0.0.1:8000/restaurant/

Access the database admin panel at: http://127.0.0.1:8000/admin/

📖 Typical Workflow
Manager (Admin): Logs into the admin panel to add raw Ingredients and create Menu Items mapped to specific Recipe Items.

Waiter: Opens the Waiter Dashboard and submits a table order.

System: Verifies stock. If sufficient, locks the inventory row, deducts raw stock, and pushes the item to the kitchen.

Chef: Opens the Kitchen Queue and advances the status of the dish to SERVED.

Cashier: Opens the Billing dashboard, adds the customer's tip, and marks the bill as PAID.

Manager: Reviews the Daily Sales Report to track total revenue and tips.
