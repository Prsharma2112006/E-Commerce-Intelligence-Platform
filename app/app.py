from flask import Flask, render_template, request
import os
import sqlite3

import pandas as pd


# =========================================================
# APPLICATION CONFIGURATION
# =========================================================

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static",
)

BASE_DIR = os.path.dirname(__file__)

DATABASE = os.path.join(
    BASE_DIR,
    "../data/ecommerce.db",
)


# =========================================================
# DATABASE
# =========================================================

def get_db_connection():
    """Create and return a SQLite database connection."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# =========================================================
# GLOBAL DASHBOARD FILTERS
# =========================================================

def get_global_filters():
    """
    Read the selected dashboard filters and return:

    - Selected filter values
    - SQL WHERE clause
    - SQL parameters
    """

    selected_state = request.args.get("state", "").strip()
    selected_payment = request.args.get("payment", "").strip()
    selected_category = request.args.get("category", "").strip()

    filters = []
    params = []

    if selected_state:
        filters.append("customer_state = ?")
        params.append(selected_state)

    if selected_payment:
        filters.append("payment_type = ?")
        params.append(selected_payment)

    if selected_category:
        filters.append("product_category_name = ?")
        params.append(selected_category)

    where_clause = (
        "WHERE " + " AND ".join(filters)
        if filters
        else ""
    )

    return (
        selected_state,
        selected_payment,
        selected_category,
        where_clause,
        params,
    )


def build_filtered_query(where_clause, extra_filters=None):
    """
    Add additional conditions to an existing global WHERE clause.
    """

    filters = []

    if where_clause:
        filters.append(
            where_clause.replace("WHERE ", "", 1)
        )

    if extra_filters:
        filters.extend(extra_filters)

    if filters:
        return "WHERE " + " AND ".join(filters)

    return ""


# =========================================================
# OVERVIEW
# =========================================================

@app.route("/")
def home():
    """Render the main business overview dashboard."""

    conn = get_db_connection()

    (
        selected_state,
        selected_payment,
        selected_category,
        where_clause,
        params,
    ) = get_global_filters()

    # -----------------------------------------------------
    # Filter options
    # -----------------------------------------------------

    states = conn.execute(
        """
        SELECT DISTINCT customer_state
        FROM ecommerce
        WHERE customer_state IS NOT NULL
        ORDER BY customer_state
        """
    ).fetchall()

    payment_types = conn.execute(
        """
        SELECT DISTINCT payment_type
        FROM ecommerce
        WHERE payment_type IS NOT NULL
        ORDER BY payment_type
        """
    ).fetchall()

    categories = conn.execute(
        """
        SELECT DISTINCT product_category_name
        FROM ecommerce
        WHERE product_category_name IS NOT NULL
        ORDER BY product_category_name
        """
    ).fetchall()

    # -----------------------------------------------------
    # KPI data
    # -----------------------------------------------------

    total_customers = conn.execute(
        f"""
        SELECT COUNT(DISTINCT customer_unique_id)
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    total_orders = conn.execute(
        f"""
        SELECT COUNT(DISTINCT order_id)
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    total_revenue = conn.execute(
        f"""
        SELECT COALESCE(SUM(total_revenue), 0)
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    average_order_value = conn.execute(
        f"""
        SELECT
            COALESCE(
                SUM(total_revenue) /
                NULLIF(COUNT(DISTINCT order_id), 0),
                0
            )
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Monthly revenue
    # -----------------------------------------------------

    monthly_revenue = conn.execute(
        f"""
        SELECT
            strftime(
                '%Y-%m',
                order_purchase_timestamp
            ) AS order_month,
            SUM(total_revenue) AS total_revenue
        FROM ecommerce
        {where_clause}
        GROUP BY order_month
        ORDER BY order_month
        """,
        params,
    ).fetchall()

    # -----------------------------------------------------
    # Customer segments
    # -----------------------------------------------------

    rfm_path = os.path.join(
        BASE_DIR,
        "../notebooks/rfm_customer_segmentation.csv",
    )

    rfm_df = pd.read_csv(rfm_path)

    filtered_customers = conn.execute(
        f"""
        SELECT DISTINCT customer_unique_id
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchall()

    filtered_customer_ids = {
        row["customer_unique_id"]
        for row in filtered_customers
    }

    if "customer_unique_id" in rfm_df.columns:
        rfm_filtered = rfm_df[
            rfm_df["customer_unique_id"].isin(
                filtered_customer_ids
            )
        ]
    else:
        rfm_filtered = rfm_df

    customer_segments = (
        rfm_filtered["customer_segment"]
        .value_counts()
        .reset_index()
    )

    customer_segments.columns = [
        "customer_segment",
        "customer_count",
    ]

    conn.close()

    return render_template(
        "index.html",
        total_customers=total_customers,
        total_orders=total_orders,
        total_revenue=total_revenue,
        average_order_value=average_order_value,
        monthly_revenue=monthly_revenue,
        customer_segments=customer_segments.to_dict(
            "records"
        ),
        states=states,
        payment_types=payment_types,
        categories=categories,
        selected_state=selected_state,
        selected_payment=selected_payment,
        selected_category=selected_category,
    )


# =========================================================
# SALES
# =========================================================

@app.route("/sales")
def sales():
    """Render the sales analytics dashboard."""

    conn = get_db_connection()

    (
        selected_state,
        selected_payment,
        selected_category,
        where_clause,
        params,
    ) = get_global_filters()

    # -----------------------------------------------------
    # Total revenue
    # -----------------------------------------------------

    total_revenue = conn.execute(
        f"""
        SELECT COALESCE(SUM(total_revenue), 0)
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Total orders
    # -----------------------------------------------------

    total_orders = conn.execute(
        f"""
        SELECT COUNT(DISTINCT order_id)
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Average order value
    # -----------------------------------------------------

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0
        else 0
    )

    # -----------------------------------------------------
    # Top revenue state
    # -----------------------------------------------------

    best_state = conn.execute(
        f"""
        SELECT
            customer_state,
            SUM(total_revenue) AS total_revenue
        FROM ecommerce
        {where_clause}
        GROUP BY customer_state
        ORDER BY total_revenue DESC
        LIMIT 1
        """,
        params,
    ).fetchone()

    best_state_name = (
        best_state["customer_state"]
        if best_state
        else "N/A"
    )

    # -----------------------------------------------------
    # Monthly revenue
    # -----------------------------------------------------

    monthly_revenue = conn.execute(
        f"""
        SELECT
            strftime(
                '%Y-%m',
                order_purchase_timestamp
            ) AS order_month,
            SUM(total_revenue) AS total_revenue
        FROM ecommerce
        {where_clause}
        GROUP BY order_month
        ORDER BY order_month
        """,
        params,
    ).fetchall()

    # -----------------------------------------------------
    # Revenue by state
    # -----------------------------------------------------

    state_revenue = conn.execute(
        f"""
        SELECT
            customer_state,
            SUM(total_revenue) AS total_revenue
        FROM ecommerce
        {where_clause}
        GROUP BY customer_state
        ORDER BY total_revenue DESC
        """,
        params,
    ).fetchall()

    # -----------------------------------------------------
    # Top product categories
    # -----------------------------------------------------

    product_where_clause = build_filtered_query(
        where_clause,
        ["product_category_name IS NOT NULL"],
    )

    product_revenue = conn.execute(
        f"""
        SELECT
            product_category_name,
            SUM(total_revenue) AS total_revenue
        FROM ecommerce
        {product_where_clause}
        GROUP BY product_category_name
        ORDER BY total_revenue DESC
        LIMIT 10
        """,
        params,
    ).fetchall()

    # -----------------------------------------------------
    # Payment performance
    # -----------------------------------------------------

    payment_where_clause = build_filtered_query(
        where_clause,
        ["payment_type IS NOT NULL"],
    )

    payment_performance = conn.execute(
        f"""
        SELECT
            payment_type,
            SUM(payment_value) AS total_payment_value
        FROM ecommerce
        {payment_where_clause}
        GROUP BY payment_type
        ORDER BY total_payment_value DESC
        """,
        params,
    ).fetchall()

    conn.close()

    return render_template(
        "sales.html",
        total_revenue=total_revenue,
        total_orders=total_orders,
        average_order_value=average_order_value,
        best_state_name=best_state_name,
        monthly_revenue=monthly_revenue,
        state_revenue=state_revenue,
        product_revenue=product_revenue,
        payment_performance=payment_performance,
        selected_state=selected_state,
        selected_payment=selected_payment,
        selected_category=selected_category,
    )


# =========================================================
# CUSTOMERS
# =========================================================

@app.route("/customers")
def customers():
    """Render the customer intelligence dashboard."""

    conn = get_db_connection()

    (
        selected_state,
        selected_payment,
        selected_category,
        where_clause,
        params,
    ) = get_global_filters()

    # -----------------------------------------------------
    # Filtered customer IDs
    # -----------------------------------------------------

    filtered_customers = conn.execute(
        f"""
        SELECT DISTINCT customer_unique_id
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchall()

    filtered_customer_ids = {
        row["customer_unique_id"]
        for row in filtered_customers
    }

    # -----------------------------------------------------
    # Load RFM data
    # -----------------------------------------------------

    rfm_path = os.path.join(
        BASE_DIR,
        "../notebooks/rfm_customer_segmentation.csv",
    )

    rfm_df = pd.read_csv(rfm_path)

    if "customer_unique_id" in rfm_df.columns:
        rfm_filtered = rfm_df[
            rfm_df["customer_unique_id"].isin(
                filtered_customer_ids
            )
        ].copy()
    else:
        rfm_filtered = rfm_df.copy()

    # -----------------------------------------------------
    # RFM segments
    # -----------------------------------------------------

    if not rfm_filtered.empty:
        rfm_segments = (
            rfm_filtered["customer_segment"]
            .value_counts()
            .reset_index()
        )

        rfm_segments.columns = [
            "customer_segment",
            "customer_count",
        ]
    else:
        rfm_segments = pd.DataFrame(
            columns=[
                "customer_segment",
                "customer_count",
            ]
        )

    # -----------------------------------------------------
    # RFM revenue
    # -----------------------------------------------------

    if not rfm_filtered.empty:
        rfm_revenue = (
            rfm_filtered
            .groupby("customer_segment")["total_revenue"]
            .sum()
            .reset_index()
            .sort_values(
                "total_revenue",
                ascending=False,
            )
        )
    else:
        rfm_revenue = pd.DataFrame(
            columns=[
                "customer_segment",
                "total_revenue",
            ]
        )

    # -----------------------------------------------------
    # RFM summary
    # -----------------------------------------------------

    if not rfm_filtered.empty:
        rfm_summary = (
            rfm_filtered
            .groupby("customer_segment")
            .agg(
                customer_count=(
                    "customer_unique_id",
                    "count",
                ),
                average_recency=(
                    "recency",
                    "mean",
                ),
                average_frequency=(
                    "frequency",
                    "mean",
                ),
                average_revenue=(
                    "total_revenue",
                    "mean",
                ),
            )
            .reset_index()
        )
    else:
        rfm_summary = pd.DataFrame(
            columns=[
                "customer_segment",
                "customer_count",
                "average_recency",
                "average_frequency",
                "average_revenue",
            ]
        )

    # -----------------------------------------------------
    # Total customers
    # -----------------------------------------------------

    total_customers = conn.execute(
        f"""
        SELECT COUNT(DISTINCT customer_unique_id)
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Repeat customers
    # -----------------------------------------------------

    repeat_customers = conn.execute(
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT
                customer_unique_id,
                COUNT(DISTINCT order_id) AS order_count
            FROM ecommerce
            {where_clause}
            GROUP BY customer_unique_id
            HAVING COUNT(DISTINCT order_id) > 1
        )
        """,
        params,
    ).fetchone()[0] or 0

    one_time_customers = (
        total_customers - repeat_customers
    )

    # -----------------------------------------------------
    # High-value customers
    # -----------------------------------------------------

    high_value_customers = conn.execute(
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT
                customer_unique_id,
                SUM(total_revenue)
                    AS total_customer_revenue
            FROM ecommerce
            {where_clause}
            GROUP BY customer_unique_id
            HAVING SUM(total_revenue) >= 500
        )
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Repeat purchase analysis
    # -----------------------------------------------------

    repeat_purchase = conn.execute(
        f"""
        SELECT
            CASE
                WHEN order_count = 1
                    THEN 'One-Time Customers'
                ELSE 'Repeat Customers'
            END AS customer_type,

            COUNT(*) AS customer_count

        FROM (
            SELECT
                customer_unique_id,
                COUNT(DISTINCT order_id)
                    AS order_count
            FROM ecommerce
            {where_clause}
            GROUP BY customer_unique_id
        )

        GROUP BY customer_type
        """,
        params,
    ).fetchall()

    # -----------------------------------------------------
    # Customer value analysis
    # -----------------------------------------------------

    customer_value = conn.execute(
        f"""
        SELECT
            CASE
                WHEN total_customer_revenue >= 500
                    THEN 'High Value'
                WHEN total_customer_revenue >= 100
                    THEN 'Medium Value'
                ELSE 'Low Value'
            END AS customer_segment,

            COUNT(*) AS customer_count,

            SUM(total_customer_revenue)
                AS total_revenue

        FROM (
            SELECT
                customer_unique_id,
                SUM(total_revenue)
                    AS total_customer_revenue
            FROM ecommerce
            {where_clause}
            GROUP BY customer_unique_id
        )

        GROUP BY customer_segment
        ORDER BY total_revenue DESC
        """,
        params,
    ).fetchall()

    conn.close()

    return render_template(
        "customers.html",
        total_customers=total_customers,
        repeat_customers=repeat_customers,
        one_time_customers=one_time_customers,
        high_value_customers=high_value_customers,
        repeat_purchase=repeat_purchase,
        customer_value=customer_value,
        rfm_segments=rfm_segments.to_dict("records"),
        rfm_revenue=rfm_revenue.to_dict("records"),
        rfm_summary=rfm_summary.to_dict("records"),
        selected_state=selected_state,
        selected_payment=selected_payment,
        selected_category=selected_category,
    )


# =========================================================
# PRODUCTS
# =========================================================

@app.route("/products")
def products():
    """Render the product analytics dashboard."""

    conn = get_db_connection()

    (
        selected_state,
        selected_payment,
        selected_category,
        where_clause,
        params,
    ) = get_global_filters()

    product_where_clause = build_filtered_query(
        where_clause,
        ["product_category_name IS NOT NULL"],
    )

    product_performance = conn.execute(
        f"""
        SELECT
            product_category_name,
            COUNT(DISTINCT order_id) AS total_orders,
            SUM(total_revenue) AS total_revenue,
            AVG(review_score) AS average_review_score
        FROM ecommerce
        {product_where_clause}
        GROUP BY product_category_name
        ORDER BY total_revenue DESC
        LIMIT 15
        """,
        params,
    ).fetchall()

    conn.close()

    return render_template(
        "products.html",
        product_performance=product_performance,
        selected_state=selected_state,
        selected_payment=selected_payment,
        selected_category=selected_category,
    )


# =========================================================
# DELIVERY
# =========================================================

@app.route("/delivery")
def delivery():
    """Render the delivery analytics dashboard."""

    conn = get_db_connection()

    (
        selected_state,
        selected_payment,
        selected_category,
        where_clause,
        params,
    ) = get_global_filters()

    # -----------------------------------------------------
    # Delivery performance
    # -----------------------------------------------------

    delivery_where_clause = build_filtered_query(
        where_clause,
        ["delivery_days IS NOT NULL"],
    )

    delivery_performance = conn.execute(
        f"""
        SELECT
            CASE
                WHEN delivery_delay > 0
                    THEN 'Late'
                ELSE 'On Time/Early'
            END AS delivery_status,

            COUNT(DISTINCT order_id)
                AS total_orders,

            AVG(delivery_days)
                AS average_delivery_days,

            AVG(delivery_delay)
                AS average_delay,

            AVG(review_score)
                AS average_review_score

        FROM ecommerce
        {delivery_where_clause}

        GROUP BY delivery_status
        """,
        params,
    ).fetchall()

    # -----------------------------------------------------
    # Total orders
    # -----------------------------------------------------

    total_orders = conn.execute(
        f"""
        SELECT COUNT(DISTINCT order_id)
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # On-time orders
    # -----------------------------------------------------

    on_time_where_clause = build_filtered_query(
        where_clause,
        ["delivery_delay <= 0"],
    )

    on_time_orders = conn.execute(
        f"""
        SELECT COUNT(DISTINCT order_id)
        FROM ecommerce
        {on_time_where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Average delivery days
    # -----------------------------------------------------

    average_delivery_days = conn.execute(
        f"""
        SELECT AVG(delivery_days)
        FROM ecommerce
        {delivery_where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Average delivery delay
    # -----------------------------------------------------

    delay_where_clause = build_filtered_query(
        where_clause,
        ["delivery_delay IS NOT NULL"],
    )

    average_delay = conn.execute(
        f"""
        SELECT AVG(delivery_delay)
        FROM ecommerce
        {delay_where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    conn.close()

    # -----------------------------------------------------
    # On-time percentage
    # -----------------------------------------------------

    on_time_percentage = (
        (on_time_orders / total_orders) * 100
        if total_orders
        else 0
    )

    return render_template(
        "delivery.html",
        delivery_performance=delivery_performance,
        total_orders=total_orders,
        on_time_percentage=on_time_percentage,
        average_delivery_days=average_delivery_days,
        average_delay=average_delay,
        selected_state=selected_state,
        selected_payment=selected_payment,
        selected_category=selected_category,
    )


# =========================================================
# SELLERS
# =========================================================

@app.route("/sellers")
def sellers():
    """Render the seller analytics dashboard."""

    conn = get_db_connection()

    (
        selected_state,
        selected_payment,
        selected_category,
        where_clause,
        params,
    ) = get_global_filters()

    # -----------------------------------------------------
    # Seller performance
    # -----------------------------------------------------

    seller_where_clause = build_filtered_query(
        where_clause,
        ["seller_id IS NOT NULL"],
    )

    seller_performance = conn.execute(
        f"""
        SELECT
            seller_id,
            COUNT(DISTINCT order_id) AS total_orders,
            SUM(total_revenue) AS total_revenue,
            AVG(review_score) AS average_review_score
        FROM ecommerce
        {seller_where_clause}
        GROUP BY seller_id
        ORDER BY total_revenue DESC
        LIMIT 10
        """,
        params,
    ).fetchall()

    # -----------------------------------------------------
    # Total sellers
    # -----------------------------------------------------

    total_sellers = conn.execute(
        f"""
        SELECT COUNT(DISTINCT seller_id)
        FROM ecommerce
        {seller_where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Total seller revenue
    # -----------------------------------------------------

    total_seller_revenue = conn.execute(
        f"""
        SELECT COALESCE(SUM(total_revenue), 0)
        FROM ecommerce
        {seller_where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Average seller rating
    # -----------------------------------------------------

    rating_where_clause = build_filtered_query(
        where_clause,
        [
            "seller_id IS NOT NULL",
            "review_score IS NOT NULL",
        ],
    )

    average_seller_rating = conn.execute(
        f"""
        SELECT COALESCE(AVG(review_score), 0)
        FROM ecommerce
        {rating_where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Top seller
    # -----------------------------------------------------

    top_seller = conn.execute(
        f"""
        SELECT
            seller_id,
            SUM(total_revenue) AS total_revenue
        FROM ecommerce
        {seller_where_clause}
        GROUP BY seller_id
        ORDER BY total_revenue DESC
        LIMIT 1
        """,
        params,
    ).fetchone()

    top_seller_id = (
        top_seller["seller_id"]
        if top_seller
        else "N/A"
    )

    top_seller_revenue = (
        top_seller["total_revenue"]
        if top_seller
        else 0
    )

    conn.close()

    return render_template(
        "sellers.html",
        seller_performance=seller_performance,
        total_sellers=total_sellers,
        total_seller_revenue=total_seller_revenue,
        average_seller_rating=average_seller_rating,
        top_seller_id=top_seller_id,
        top_seller_revenue=top_seller_revenue,
        selected_state=selected_state,
        selected_payment=selected_payment,
        selected_category=selected_category,
    )


# =========================================================
# PAYMENTS
# =========================================================

@app.route("/payments")
def payments():
    """Render the payment analytics dashboard."""

    conn = get_db_connection()

    (
        selected_state,
        selected_payment,
        selected_category,
        where_clause,
        params,
    ) = get_global_filters()

    # -----------------------------------------------------
    # Payment performance
    # -----------------------------------------------------

    payment_where_clause = build_filtered_query(
        where_clause,
        ["payment_type IS NOT NULL"],
    )

    payment_performance = conn.execute(
        f"""
        SELECT
            payment_type,

            COUNT(DISTINCT order_id)
                AS total_orders,

            COALESCE(
                SUM(payment_value),
                0
            ) AS total_payment_value,

            COALESCE(
                AVG(payment_value),
                0
            ) AS average_payment_value

        FROM ecommerce

        {payment_where_clause}

        GROUP BY payment_type

        ORDER BY total_payment_value DESC
        """,
        params,
    ).fetchall()

    # -----------------------------------------------------
    # Total payment value
    # -----------------------------------------------------

    total_payment_value = conn.execute(
        f"""
        SELECT COALESCE(
            SUM(payment_value),
            0
        )
        FROM ecommerce
        {where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Total payment orders
    # -----------------------------------------------------

    total_payment_orders = conn.execute(
        f"""
        SELECT COUNT(DISTINCT order_id)
        FROM ecommerce
        {payment_where_clause}
        """,
        params,
    ).fetchone()[0] or 0

    # -----------------------------------------------------
    # Average payment value
    # -----------------------------------------------------

    average_payment_value = (
        total_payment_value / total_payment_orders
        if total_payment_orders > 0
        else 0
    )

    # -----------------------------------------------------
    # Top payment method
    # -----------------------------------------------------

    top_payment_method = conn.execute(
        f"""
        SELECT
            payment_type,
            COUNT(DISTINCT order_id)
                AS total_orders

        FROM ecommerce

        {payment_where_clause}

        GROUP BY payment_type

        ORDER BY total_orders DESC

        LIMIT 1
        """,
        params,
    ).fetchone()

    top_payment_method_name = (
        top_payment_method["payment_type"]
        if top_payment_method
        else "N/A"
    )

    conn.close()

    return render_template(
        "payments.html",
        payment_performance=payment_performance,
        total_payment_value=total_payment_value,
        total_payment_orders=total_payment_orders,
        average_payment_value=average_payment_value,
        top_payment_method_name=top_payment_method_name,
        selected_state=selected_state,
        selected_payment=selected_payment,
        selected_category=selected_category,
    )


# =========================================================
# APPLICATION ENTRY POINT
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)