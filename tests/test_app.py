import unittest
import json
from app import create_app, db

class BaseTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

class AuthTestCase(BaseTestCase):
    def test_register_admin(self):
        response = self.client.post(
            '/auth/register',
            data=json.dumps({'username': 'admin', 'password': 'password', 'role': 'admin'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)

    def test_register_client(self):
        response = self.client.post(
            '/auth/register',
            data=json.dumps({'username': 'client', 'password': 'password'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)

    def test_login(self):
        self.client.post(
            '/auth/register',
            data=json.dumps({'username': 'client', 'password': 'password'}),
            content_type='application/json'
        )
        response = self.client.post(
            '/auth/login',
            data=json.dumps({'username': 'client', 'password': 'password'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('access_token', response.get_json())

class AdminTestCase(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.client.post(
            '/auth/register',
            data=json.dumps({'username': 'admin', 'password': 'password', 'role': 'admin'}),
            content_type='application/json'
        )
        response = self.client.post(
            '/auth/login',
            data=json.dumps({'username': 'admin', 'password': 'password'}),
            content_type='application/json'
        )
        self.admin_token = response.get_json()['access_token']

    def test_add_book(self):
        response = self.client.post(
            '/admin/books',
            headers={'Authorization': f'Bearer {self.admin_token}'},
            data=json.dumps({'title': 'Test Book', 'author': 'Test Author'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)

class ClientTestCase(BaseTestCase):
    def setUp(self):
        super().setUp()
        # Register admin and add a book
        self.client.post('/auth/register', data=json.dumps({'username': 'admin', 'password': 'password', 'role': 'admin'}), content_type='application/json')
        login_res = self.client.post('/auth/login', data=json.dumps({'username': 'admin', 'password': 'password'}), content_type='application/json')
        admin_token = login_res.get_json()['access_token']
        self.client.post('/admin/books', headers={'Authorization': f'Bearer {admin_token}'}, data=json.dumps({'title': 'Test Book', 'author': 'Test Author'}), content_type='application/json')

        # Register and login client
        self.client.post('/auth/register', data=json.dumps({'username': 'client', 'password': 'password'}), content_type='application/json')
        login_res = self.client.post('/auth/login', data=json.dumps({'username': 'client', 'password': 'password'}), content_type='application/json')
        self.client_token = login_res.get_json()['access_token']

    def test_get_books(self):
        response = self.client.get('/client/books', headers={'Authorization': f'Bearer {self.client_token}'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 1)

    def test_add_to_shelf(self):
        response = self.client.post(
            '/client/shelf',
            headers={'Authorization': f'Bearer {self.client_token}'},
            data=json.dumps({'book_id': 1, 'status': 'want to read'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)

    def test_add_review(self):
        response = self.client.post(
            '/client/reviews',
            headers={'Authorization': f'Bearer {self.client_token}'},
            data=json.dumps({'book_id': 1, 'rating': 5, 'review_text': 'Great book!'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)

    def test_update_profile(self):
        response = self.client.put(
            '/client/profile',
            headers={'Authorization': f'Bearer {self.client_token}'},
            data=json.dumps({'username': 'new_client_name'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
