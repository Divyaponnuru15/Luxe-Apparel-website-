# 🛍️ Luxe Apparel – Full Stack Django E-commerce Website


A modern full-stack **Django-based E-commerce Web Application** that allows customers to browse apparel products, manage their shopping cart, and place orders while providing administrators with a complete inventory and product management system.

The project demonstrates full-stack web development concepts including authentication, database management, inventory tracking, product management, and deployment.

---

# 🌐 Live Demo
https://luxe-apparel-website.onrender.com/


## 🏠 Home Page

<img width="1904" height="919" alt="Screenshot 2026-07-08 195147" src="https://github.com/user-attachments/assets/cdbb2dc7-4fe3-4e64-8ca6-494f5fc4080e" />



## 👕 Product Listing

<img width="1881" height="899" alt="Screenshot 2026-07-08 195351" src="https://github.com/user-attachments/assets/06175504-ba69-456e-90fe-4aa1d28dded7" />


---

## 🛒 Shopping Cart

<img width="1889" height="911" alt="Screenshot 2026-07-08 195452" src="https://github.com/user-attachments/assets/8a80ec3f-365f-4615-8c54-85bd6c0c4eb4" />


## 💳 Checkout

<img width="1589" height="885" alt="Screenshot 2026-07-08 195537" src="https://github.com/user-attachments/assets/b106d63c-3ce1-4261-bc3d-c5b18b9b61a3" />


## 🔐 Admin Dashboard

<img width="1877" height="913" alt="Screenshot 2026-07-08 195705" src="https://github.com/user-attachments/assets/d1a54d53-d2af-417d-86e2-74d84fced0b3" />


# ✨ Features

### Customer Features

* User Registration
* Secure Login & Logout
* Browse Products
* View Product Images
* Shopping Cart
* Checkout Process
* Order Placement
* Responsive User Interface

### Admin Features

* Admin Authentication
* Add New Products
* Update Product Details
* Delete Products
* Upload Product Images
* Inventory Management
* Stock Management
* Reserved Stock Handling
* Product Listing Management

---

# 📦 Inventory Management

The application includes an inventory management system to ensure accurate stock tracking and prevent overselling.

### Key Features

- Automatically tracks available product stock.
- Reserves stock when a customer places an order.
- Prevents customers from purchasing products that are out of stock.
- Updates inventory after successful order placement.
- Helps administrators efficiently manage product availability.
---

# 🛠 Tech Stack

### Backend

* Python
* Django 4.2.30

### Database

* PostgreSQL (Supabase)

### Frontend

* HTML5
* CSS3
* JavaScript

### Deployment

* Render
* Gunicorn
* WhiteNoise

### Libraries

* Pillow
* psycopg2-binary
* python-dotenv



# ⚙ Installation

Clone the repository

```bash
git clone https://github.com/Divyaponnuru15/Luxe-Apparel.git
```

Navigate to the project folder

```bash
cd Luxe-Apparel
```

Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment

Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run migrations

```bash
python manage.py migrate
```

Start the development server

```bash
python manage.py runserver
```

Open your browser

```text
http://127.0.0.1:8000/
```



