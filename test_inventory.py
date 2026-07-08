from ApparelApp.db import check_available_stock, create_reservation


product_id = "3"

# Check stock before reservation
available = check_available_stock(product_id, 2)

print("Stock available:", available)


if available:
    result = create_reservation(
        productid=product_id,
        user_id="test_user",
        quantity=2
    )

    print("Reservation created:", result)