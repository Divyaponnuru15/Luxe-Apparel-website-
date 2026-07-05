from django.shortcuts import render
from django.http import HttpResponse
from django.core.files.storage import FileSystemStorage
import datetime

from .db import get_connection


# ---------------------------
# GLOBAL STATE (temporary)
# ---------------------------
username = ''
types = '-'
style = '-'
brand = '-'
cart = []



# ---------------------------
# TRACK ORDER
# ---------------------------
def TrackOrder(request):
    global username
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
    global username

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
    global username
    return render(request, 'UserScreen.html', {
        'message': 'Welcome ' + username,
        'username': username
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


# ---------------------------
# PAYMENT
# ---------------------------
def PaymentAction(request):
    global username, cart

    if request.method == 'POST':
        amount = request.POST.get('t1', '')
        card = request.POST.get('t2', '')
        cvv = request.POST.get('t3', '')

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        contact, address = getPurchaserDetails(username)
        purchaser = f"Phone : {contact} Address : {address}"

        pids = ""
        products = ""

        for pid in cart:
            pids += pid + ", "
            pname, _ = getProductDetails(pid)
            products += pname + ", "

        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("""
                INSERT INTO customer_order
                (purchaser_name, product_id, purchase_date,
                 purchaser_details, product_details, amount,
                 card_no, cvv_no)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """, (username, pids, now, purchaser, products, amount, card, cvv))
            con.commit()

        cart.clear()

        return render(request, 'UserScreen.html', {
            'message': 'Order Confirmed'
        })


# ---------------------------
# CATALOG
# ---------------------------
def getCatalogueData():
    products = []

    con = get_connection()
    with con:
        cur = con.cursor()

        cur.execute("""
            SELECT productid, productname, product_type,
                   product_style, product_brand, cost,
                   description, image
            FROM addproduct
        """)

        rows = cur.fetchall()

        for row in rows:
            products.append({
                'productid': str(row[0]),
                'productname': str(row[1]),
                'product_type': str(row[2]),
                'product_style': str(row[3]),
                'product_brand': str(row[4]),
                'cost': str(row[5]),
                'description': str(row[6]),
                'image': str(row[7])
            })

    return products

# ---------------------------
# CART
# ---------------------------
def AddCart(request):
    global cart

    pid = request.GET['pid']
    cart.append(pid)

    return render(request, 'ProductList.html', {
        'products': getCatalogueData()
    })


def ViewCart(request):
    global cart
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


def RemoveCart(request):
    global cart

    pid = request.GET['pid']
    if pid in cart:
        cart.remove(pid)

    return render(request, 'ProductList.html', {
        'products': getCatalogueData()
    })


def Checkout(request):
    global cart
    total = 0

    for pid in cart:
        _, cost = getProductDetails(pid)
        total += float(cost)

    return render(request, 'Purchase.html', {
        'total': str(total)
    })


# ---------------------------
# SEARCH
# ---------------------------
def SearchItemData(request):
    global types, style, brand

    types = request.POST.get('t1', '-')
    style = request.POST.get('t2', '-')
    brand = request.POST.get('t3', '-')

    return render(request, 'ProductList.html', {
        'products': getCatalogueData()
    })


# ---------------------------
# ADD PRODUCT
# ---------------------------
def AddProductData(request):
    if request.method == 'POST':
        pname = request.POST.get('t1')
        ptype = request.POST.get('t2')
        style = request.POST.get('t3')
        brand = request.POST.get('t4')
        cost = request.POST.get('t5')
        desc = request.POST.get('t6')
        myfile = request.FILES['t7']

        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("SELECT MAX(CAST(productid AS INTEGER)) FROM addproduct")
            row = cur.fetchone()

            if row[0] is None:
                count = 1
            else:
             count = row[0] + 1

        fs = FileSystemStorage()
        fs.save(f'ApparelApp/static/products/{count}.png', myfile)

        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("""
            INSERT INTO addproduct
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """, (str(count), pname, ptype, style, brand, cost, desc, f'{count}.png'))

        return render(request, 'AddProduct.html', {
            'message': 'Product Added Successfully'
        })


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
    global username

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')

        con = get_connection()
        with con:
            cur = con.cursor()
            cur.execute("SELECT * FROM register WHERE username=%s AND password=%s", (u, p))

            if cur.fetchone():
                username = u
                return render(request, 'UserScreen.html', {'message': 'Welcome ' + u})

        return render(request, 'Login.html', {'message': 'Invalid login'})


def AdminLoginAction(request):
    global username

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')

        if u == 'admin' and p == 'admin':
            username = 'admin'
            return render(request, 'AdminScreen.html', {'message': 'Welcome Admin'})

        return render(request, 'AdminLogin.html', {'message': 'Invalid login'})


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
            'image': row[7]
        }

    return render(request, 'ProductDetail.html', {'p': product})

def ViewProducts(request):
    products = getCatalogueData()

    return render(request, "ViewProducts.html", {
        "products": products
    })

def DeleteProduct(request):
    pid = request.GET.get("pid")

    con = get_connection()

    with con:
        cur = con.cursor()

        cur.execute(
            "DELETE FROM addproduct WHERE productid=%s",
            (pid,)
        )

        con.commit()

    return render(request, "ViewProducts.html", {
        "products": getCatalogueData(),
        "message": "Product deleted successfully"
    })