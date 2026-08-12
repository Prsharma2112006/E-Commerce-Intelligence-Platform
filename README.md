# E-Commerce Intelligence Platform

An end-to-end e-commerce analytics dashboard built with Python, Flask, SQL, Pandas, and Chart.js.

## Overview

The E-Commerce Intelligence Platform transforms raw e-commerce data into an interactive business intelligence dashboard.

The platform provides insights into:

- Sales performance
- Customer behavior
- Customer segmentation
- Product performance
- Delivery performance
- Seller performance
- Payment analytics
- State-wise business performance

## Features

### 📊 Sales Analytics
- Revenue analysis
- Monthly sales trends
- Order performance
- Sales KPIs

### 👥 Customer Intelligence
- Customer segmentation
- RFM analysis
- Customer value analysis
- Repeat purchase behavior

### 📦 Product Analytics
- Product performance
- Category-level analysis
- Product sales insights

### 🚚 Delivery Analytics
- On-time delivery performance
- Late delivery analysis
- Delivery time analysis
- Delivery variance
- Customer review comparison

### 🏪 Seller Analytics
- Seller performance
- Seller order volume
- Seller revenue insights

### 💳 Payment Analytics
- Payment method analysis
- Payment performance
- Order payment insights

### 🌎 Geographic Analysis
- State-wise sales performance
- Customer distribution
- Regional business insights

## Tech Stack

- Python
- Flask
- Pandas
- NumPy
- SQLite
- SQL
- Chart.js
- HTML5
- CSS3
- Jupyter Notebook

## Dataset

This project uses the Brazilian E-Commerce Public Dataset by Olist.

The dataset contains information about:

- Customers
- Orders
- Products
- Sellers
- Payments
- Reviews
- Order items
- Geolocation

## Project Structure

```text
E-Commerce Intelligence Platform/
│
├── app/
│   └── app.py
│
├── data/
│   ├── ecommerce.db
│   ├── olist_customers_dataset.csv
│   ├── olist_orders_dataset.csv
│   ├── olist_order_items_dataset.csv
│   ├── olist_order_payments_dataset.csv
│   ├── olist_order_reviews_dataset.csv
│   ├── olist_products_dataset.csv
│   ├── olist_sellers_dataset.csv
│   └── ...
│
├── notebooks/
│   ├── 01_Ecommerce_Analysis.ipynb
│   ├── customer_value_segments.csv
│   ├── monthly_revenue.csv
│   └── ...
│
├── static/
│   ├── charts-theme.js
│   └── style.css
│
├── templates/
│   ├── index.html
│   ├── sales.html
│   ├── customers.html
│   ├── products.html
│   ├── delivery.html
│   ├── sellers.html
│   └── payments.html
│
├── .gitignore
├── requirements.txt
└── README.md