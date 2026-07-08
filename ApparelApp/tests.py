import os
from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.conf import settings

class AddProductTest(TestCase):
    def setUp(self):
        self.client = Client()
        # Set session variable for admin login
        session = self.client.session
        session['username'] = 'admin'
        session.save()

    def test_add_product_image_upload(self):
        # Create a dummy image gif
        small_gif = (
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00'
            b'\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00'
            b'\x01\x00\x01\x00\x00\x02\x02\x4c\x01\x00\x3b'
        )
        myfile = SimpleUploadedFile("test_product_image.gif", small_gif, content_type="image/gif")

        post_data = {
            't1': 'Test Product App',
            't2': 'Jeans',
            't3': 'Casual',
            't4': 'Pepe',
            't5': '999.00',
            't6': 'Test description of product',
            't7': myfile,
            't8': '10'
        }

        # Make the request
        response = self.client.post('/AddProduct.html', post_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Product Added Successfully")

        # Now, verify where the file was saved using database lookup.
        from ApparelApp.db import get_connection
        con = get_connection()
        row = None
        try:
            with con:
                cur = con.cursor()
                cur.execute("SELECT image FROM addproduct WHERE productname='Test Product App'")
                row = cur.fetchone()
        finally:
            con.close()
        
        self.assertIsNotNone(row)
        filename = row[0]
        self.assertTrue(filename.endswith('.gif'))

        # Check in ApparelApp/static/products
        source_path = os.path.join('ApparelApp', 'static', 'products', filename)
        self.assertTrue(os.path.exists(source_path), f"File not found in source path: {source_path}")

        # Check in settings.STATIC_ROOT
        if hasattr(settings, 'STATIC_ROOT') and settings.STATIC_ROOT:
            dest_path = os.path.join(settings.STATIC_ROOT, 'products', filename)
            self.assertTrue(os.path.exists(dest_path), f"File not found in destination path: {dest_path}")

        # Clean up files created during the test
        if os.path.exists(source_path):
            os.remove(source_path)
        if hasattr(settings, 'STATIC_ROOT') and settings.STATIC_ROOT:
            dest_path = os.path.join(settings.STATIC_ROOT, 'products', filename)
            if os.path.exists(dest_path):
                os.remove(dest_path)

        # Clean up DB entry
        con = get_connection()
        try:
            with con:
                cur = con.cursor()
                cur.execute("DELETE FROM addproduct WHERE productname='Test Product App'")
                con.commit()
        finally:
            con.close()
