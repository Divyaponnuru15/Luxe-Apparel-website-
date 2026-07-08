from itertools import count
import os
from urllib import request

from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
import datetime
import uuid


from .db import (
    get_connection,
    check_available_stock,
    create_reservation
)


# ---------------------------
# GLOBAL STATE (temporary)
# ---------------------------

# ---------------------------
# TRACK ORDER
# ---------------------------
def TrackOrder(request):
    username = request.session.get('username')
    orders = []

    con = get_connection()
    with con:
        cur = con.cursor()
        cur.execute("SELECT * FROM customer_order")
        rows = cur.fetchall()

        for row in rows:
            if row[0] == username:
                orders.append({
                    'purchaser_name': row[0],
                    'product_id': row[1],
                    'purchase_date': str(row[2]),
                    'purchaser_details': row[3],
                    'product_details': row[4],
                    'amount': str(row[5]),
                    'card_no': str(row[6])
                })

    return render(request, 'TrackOrder.html', {'orders': orders})


# ---------------------------
# VIEW FEEDBACK
# ---------------------------
def ViewFeedback(request):
    feedbacks = []

    con = get_connection()
    with con:
        cur = con.cursor()
        cur.execute("SELECT * FROM feedback")
        rows = cur.fetchall()

        for row in rows:
            feedbacks.append({
                'username': row[0],
                'feedback': row[1],
                'date': str(row[2])
            })

    return render(request, 'ViewFeedback.html', {'feedbacks': feedbacks})


# ---------------------------
# FEEDBACK ACTION
# ---------------------------
def FeedbackAction(request):
    username = request.session.get('username')

    if request.method == 'POST':
        feedback = request.POST.get('t1', '')
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute(
                "INSERT INTO feedback(username, feedback, feedback_date) VALUES(%s, %s, %s)",
                (username, feedback, now)
            )
            con.commit()

        return render(request, 'Feedback.html', {
            'message': 'Your feedback sent to admin for review'
        })


def Feedback(request):
    return render(request, 'Feedback.html')


def index(request):
    return render(request, 'index.html')


def UserHome(request):

    username = request.session.get('username','Guest')

    return render(request,'UserScreen.html',{
        'message':'Welcome '+username,
        'username':username
    })


def Login(request):
    return render(request, 'Login.html')


def AdminLogin(request):
    return render(request, 'AdminLogin.html')


def Register(request):
    return render(request, 'Register.html')


def AddProduct(request):
    return render(request, 'AddProduct.html')


# ---------------------------
# VIEW ORDERS (ADMIN)
# ---------------------------
def ViewOrders(request):
    if request.session.get("username") != "admin":
      return render(request, "AdminLogin.html")
    orders = []

    con = get_connection()
    with con:
        cur = con.cursor()
        cur.execute("SELECT * FROM customer_order")
        rows = cur.fetchall()

        for row in rows:
            orders.append({
                'purchaser_name': row[0],
                'product_id': row[1],
                'purchase_date': str(row[2]),
                'purchaser_details': row[3],
                'product_details': row[4],
                'amount': str(row[5]),
                'card_no': str(row[6])
            })

    return render(request, 'ViewOrders.html', {'orders': orders})


def ItemSearch(request):
    return render(request, 'ItemSearch.html')


def About(request):
    return render(request, 'About.html')


# ---------------------------
# HELPERS
# ---------------------------
def getPurchaserDetails(name):
    con = get_connection()

    with con:
        cur = con.cursor()
        cur.execute("SELECT address, contact FROM register WHERE username=%s", (name,))
        row = cur.fetchone()

        if row:
            return row[1], row[0]

    return '', ''


def getProductDetails(pid):
    con = get_connection()

    with con:
        cur = con.cursor()
        cur.execute("SELECT productname, cost FROM addproduct WHERE productid=%s", (pid,))
        row = cur.fetchone()

        if row:
            return row[0], str(row[1])

    return '', ''

def getCatalogueData(request):
    products = []

    types = request.session.get("type", "-")
    style = request.session.get("style", "-")
    brand = request.session.get("brand", "-")

    query = """
        SELECT productid,
        productname,
        product_type,
        product_style,
        product_brand,
        cost,
        description,
        image,
        stock_quantity,
        reserved_quantity
        FROM addproduct
        WHERE 1=1
        """

    params = []

    if types != "-":
        query += " AND product_type=%s"
        params.append(types)

    if style != "-":
        query += " AND product_style=%s"
        params.append(style)

    if brand != "-":
        query += " AND product_brand=%s"
        params.append(brand)

    con = get_connection()

    with con:
        cur = con.cursor()
        cur.execute(query, tuple(params))
        rows = cur.fetchall()

        for row in rows:
            products.append({
                "productid": row[0],
                "productname": row[1],
                "product_type": row[2],
                "product_style": row[3],
                "product_brand": row[4],
                "cost": row[5],
                "description": row[6],
                "image": row[7],
                "stock_quantity": row[8],
                "available_stock": row[8] - row[9]
                
            })

    return products
   
def Checkout(request):
    cart = request.session.get('cart', [])

    cart_items = []
    total = 0

    for pid in cart:
        pname, cost = getProductDetails(pid)

        cart_items.append({
            'productid': pid,
            'productname': pname,
            'cost': cost
        })

        total += float(cost)

    return render(request, 'Checkout.html', {
        'cart_items': cart_items,
        'amount': total
    })



# ---------------------------
# ---------------------------
# PAYMENT
# ---------------------------
def PaymentAction(request):

    username = request.session.get('username')
    cart = request.session.get('cart', [])

    if request.method == 'POST':

        amount = request.POST.get('t1')
        card = request.POST.get('t2')
        cvv = request.POST.get('t3')

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        contact, address = getPurchaserDetails(username)
        purchaser = f"Phone : {contact} Address : {address}"

        product_ids = []
        product_names = []


        # ---------------------------------
        # GET PRODUCTS FROM CART
        # Reservation already done in AddCart
        # ---------------------------------
        for pid in cart:

            product_ids.append(str(pid))

            pname, _ = getProductDetails(pid)
            product_names.append(pname)



        # ---------------------------------
        # CREATE ORDER
        # ---------------------------------

        con = get_connection()

        with con:
            cur = con.cursor()

            cur.execute("""
                INSERT INTO customer_order
                (
                    purchaser_name,
                    product_id,
                    purchase_date,
                    purchaser_details,
                    product_details,
                    amount,
                    card_no,
                    cvv_no
                )
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                username,
                ", ".join(product_ids),
                now,
                purchaser,
                ", ".join(product_names),
                amount,
                card,
                cvv
            ))

            con.commit()



        # ---------------------------------
        # UPDATE STOCK AFTER PAYMENT
        # ---------------------------------

        con = get_connection()

        with con:

            cur = con.cursor()

            for pid in cart:

                cur.execute("""
                    UPDATE addproduct
                    SET
                        stock_quantity = stock_quantity - 1,
                        reserved_quantity = reserved_quantity - 1
                    WHERE productid=%s
                """, (pid,))


                cur.execute("""
                    DELETE FROM stock_reservation
                    WHERE productid=%s
                    AND user_id=%s
                """,
                (pid, username))


            con.commit()



        # ---------------------------------
        # CLEAR CART
        # ---------------------------------

        request.session['cart'] = []

        request.session["type"] = "-"
        request.session["style"] = "-"
        request.session["brand"] = "-"

        request.session.modified = True


        return render(request, "UserScreen.html", {
            "message": "Order Confirmed"
        })


# CART
# ADD TO CART
# ---------------------------
def AddCart(request):

    username = request.session.get("username")

    cart = request.session.get("cart", [])

    pid = request.GET.get("pid")

    if check_available_stock(pid, 1):

        if create_reservation(pid, username, 1):

            # Add product every time
            cart.append(pid)

            request.session["cart"] = cart
            request.session.modified = True

            message = "Product added to cart"

        else:
            message = "Reservation failed"

    else:

        message = "Product is out of stock"

    return render(request, "ProductList.html", {
        "products": getCatalogueData(request),
        "message": message
    })


def ViewCart(request):
    cart = request.session.get('cart', [])
    cart_items = []

    for pid in cart:
        pname, cost = getProductDetails(pid)
        cart_items.append({
            'productid': pid,
            'productname': pname,
            'cost': cost
        })

    return render(request, 'ViewCart.html', {
        'cart_items': cart_items
    })


# ---------------------------
# REMOVE FROM CART
# ---------------------------
def RemoveCart(request):

    username = request.session.get("username")

    cart = request.session.get("cart", [])

    pid = request.GET.get("pid")

    if pid in cart:

        # Remove only one product
        cart.remove(pid)

        request.session["cart"] = cart
        request.session.modified = True

        con = get_connection()

        with con:

            cur = con.cursor()

            # Release one reserved stock
            cur.execute("""
                UPDATE addproduct
                SET reserved_quantity = reserved_quantity - 1
                WHERE productid=%s
                AND reserved_quantity > 0
            """, (pid,))

            # Delete only one reservation
            cur.execute("""
                DELETE FROM stock_reservation
                WHERE ctid IN (
                    SELECT ctid
                    FROM stock_reservation
                    WHERE productid=%s
                    AND user_id=%s
                    LIMIT 1
                )
            """, (pid, username))

            con.commit()

    return render(request, "ProductList.html", {
        "products": getCatalogueData(request),
        "message": "Product removed from cart"
    })


# ---------------------------
# SEARCH
# ---------------------------
def SearchItemData(request):

    request.session["type"] = request.POST.get("t1", "-")
    request.session["style"] = request.POST.get("t2", "-")
    request.session["brand"] = request.POST.get("t3", "-")

    return render(request, "ProductList.html", {
        "products": getCatalogueData(request)
    })


# ---------------------------
# ADD PRODUCT
def AddProduct(request):
    if request.session.get("username") != "admin":
        return render(request, "AdminLogin.html")

    if request.method == "POST":

        pname = request.POST.get('t1')
        ptype = request.POST.get('t2')
        style = request.POST.get('t3')
        brand = request.POST.get('t4')
        cost = request.POST.get('t5')
        desc = request.POST.get('t6')
        stock = int(request.POST.get('t8'))
        myfile = request.FILES['t7']

        con = get_connection()
        try:
            with con:
                cur = con.cursor()
                cur.execute("SELECT MAX(CAST(productid AS INTEGER)) FROM addproduct")
                row = cur.fetchone()
        finally:
            con.close()

        if row[0] is None:
          count = 1
        else:
          count = row[0] + 1

        # Save image inside static/products
        upload_path = os.path.join('ApparelApp', 'static', 'products')
        os.makedirs(upload_path, exist_ok=True)
        
        fs = FileSystemStorage(location=upload_path)
        
        ext = myfile.name.split('.')[-1]
        filename = f"{uuid.uuid4()}.{ext}"
        
        fs.save(filename, myfile)

        # Also save to staticfiles/products if STATIC_ROOT is defined (for production/DEBUG=False serving)
        from django.conf import settings
        if hasattr(settings, 'STATIC_ROOT') and settings.STATIC_ROOT:
            static_root_products = os.path.join(settings.STATIC_ROOT, 'products')
            os.makedirs(static_root_products, exist_ok=True)
            fs_static = FileSystemStorage(location=static_root_products)
            myfile.seek(0)
            fs_static.save(filename, myfile)
           
        con = get_connection()
        try:
            with con:
                cur = con.cursor()
                cur.execute("""
                    INSERT INTO addproduct
                    (
                        productid,
                        productname,
                        product_type,
                        product_style,
                        product_brand,
                        cost,
                        description,
                        image,
                        stock_quantity,
                        reserved_quantity
                    )
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    str(count),
                    pname,
                    ptype,
                    style,
                    brand,
                    cost,
                    desc,
                    filename,
                    stock,
                    0
                ))
                con.commit()
        finally:
            con.close()

        return render(request, "AddProduct.html", {
            "message": "Product Added Successfully"
        })

    return render(request, "AddProduct.html")

# ---------------------------
# AUTH
# ---------------------------
def Signup(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        c = request.POST.get('contact')
        e = request.POST.get('email')
        a = request.POST.get('address')

        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("SELECT username FROM register WHERE username=%s OR email=%s", (u, e))
            if cur.fetchone():
                return render(request, 'Register.html', {'message': 'User Exists'})

            cur.execute("""
                INSERT INTO register(username,password,contact,email,address)
                VALUES (%s,%s,%s,%s,%s)
            """, (u, p, c, e, a))
            con.commit()

        return render(request, 'Register.html', {'message': 'Signup Success'})


def UserLogin(request):

    if request.method == 'POST':

        u = request.POST.get('username')
        p = request.POST.get('password')

        con = get_connection()

        with con:

            cur = con.cursor()

            cur.execute(
                "SELECT * FROM register WHERE username=%s AND password=%s",
                (u, p)
            )

            if cur.fetchone():

                request.session['username'] = u

                return render(
                    request,
                    'UserScreen.html',
                    {'message': 'Welcome ' + u}
                )

        return render(
            request,
            'Login.html',
            {'message': 'Invalid login'}
        )
def AdminLoginAction(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        if username == 'admin' and password == 'admin':

            request.session['username'] = 'admin'

            return render(request, 'AdminScreen.html', {
                'message': 'Welcome Admin'
            })

    return render(request, 'AdminLogin.html', {
        'message': 'Invalid login'
    })

def ProductDetail(request):
    pid = request.GET.get('pid')

    con = get_connection()
    with con:
        cur = con.cursor()
        cur.execute("SELECT * FROM addproduct WHERE productid=%s", (pid,))
        row = cur.fetchone()

    product = None
    if row:
        product = {
        'productid': row[0],
        'productname': row[1],
        'product_type': row[2],
        'product_style': row[3],
        'product_brand': row[4],
        'cost': row[5],
        'description': row[6],
        'image': row[7],
        'stock': row[8]
        }

    return render(request, 'ProductDetail.html', {'p': product})

def ViewProducts(request):

    products = getCatalogueData(request)

    return render(request, "ViewProducts.html", {
        "products": products
    })
def DeleteProduct(request):
    if request.session.get("username") != "admin":
        return render(request, "AdminLogin.html")

    pid = request.GET.get("pid")

    print("Deleting Product:", pid)

    try:
        con = get_connection()

        with con:
            cur = con.cursor()

            cur.execute(
                "DELETE FROM addproduct WHERE productid=%s",
                (pid,)
            )

            con.commit()

        print("Deleted Successfully")

    except Exception as e:
        print("DELETE ERROR:", e)

        return render(request,"ViewProducts.html",{
            "products":getCatalogueData(request),
            "message":str(e)
        })

    return render(request,"ViewProducts.html",{
        "products":getCatalogueData(request),
        "message":"Deleted Successfully"
    })