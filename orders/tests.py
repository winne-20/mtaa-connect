from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from accounts.models import User
from services.models import Category, Service


class PlatformFlowTests(APITestCase):
    """Walks through the whole journey: register, create service, search, order."""

    def setUp(self):
        self.category = Category.objects.get(name='Laundry')  # created by migration

    def register(self, username, role):
        res = self.client.post('/api/auth/register/', {
            'username': username, 'password': 'secret123', 'role': role,
        })
        self.assertEqual(res.status_code, 201, res.data)
        return res.data['token']

    def as_user(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token}')

    def test_full_order_flow(self):
        provider = self.register('mama_fua', 'provider')
        customer = self.register('jane', 'customer')

        # Provider creates a service
        self.as_user(provider)
        res = self.client.post('/api/services/', {
            'category': self.category.id, 'title': 'Wash & fold',
            'price': '150.00', 'location': 'Westlands',
        })
        self.assertEqual(res.status_code, 201, res.data)
        service_id = res.data['id']

        # Customer searches and filters
        self.as_user(customer)
        res = self.client.get('/api/services/?search=wash&max_price=200&location=west')
        self.assertEqual(res.data['count'], 1)
        res = self.client.get('/api/services/?max_price=100')
        self.assertEqual(res.data['count'], 0)

        # Customer places an order
        res = self.client.post('/api/orders/', {
            'service': service_id, 'quantity': 3, 'address': '12 Riverside Dr',
        })
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(res.data['total_price'], '450.00')
        order_id = res.data['id']
        url = f'/api/orders/{order_id}/'

        # Customer can't accept their own order
        self.assertEqual(self.client.post(url + 'accept/').status_code, 403)

        # Provider sees the order, accepts it, then arrives
        self.as_user(provider)
        self.assertEqual(self.client.get('/api/orders/').data['count'], 1)
        self.assertEqual(self.client.post(url + 'accept/').data['status'], 'accepted')
        self.assertEqual(self.client.post(url + 'arrive/').data['status'], 'on_site')

        # Provider confirms done -> still on_site until customer confirms too
        res = self.client.post(url + 'complete/')
        self.assertEqual(res.data['status'], 'on_site')
        self.assertTrue(res.data['provider_confirmed'])

        self.as_user(customer)
        res = self.client.post(url + 'complete/')
        self.assertEqual(res.data['status'], 'completed')
        self.assertIsNotNone(res.data['completed_at'])

    def test_wrong_order_of_steps_is_rejected(self):
        provider = self.register('gasman', 'provider')
        customer = self.register('tom', 'customer')
        provider_user = User.objects.get(username='gasman')
        service = Service.objects.create(
            provider=provider_user, category=self.category,
            title='6kg refill', price=1200, location='Kilimani',
        )
        self.as_user(customer)
        order_id = self.client.post('/api/orders/', {
            'service': service.id, 'address': 'Home',
        }).data['id']

        # Can't arrive before accepting
        self.as_user(provider)
        res = self.client.post(f'/api/orders/{order_id}/arrive/')
        self.assertEqual(res.status_code, 400)

    def test_customer_cannot_create_service(self):
        self.as_user(self.register('jane', 'customer'))
        res = self.client.post('/api/services/', {
            'category': self.category.id, 'title': 'x', 'price': '10', 'location': 'y',
        })
        self.assertEqual(res.status_code, 403)

    def test_cannot_register_as_admin(self):
        res = self.client.post('/api/auth/register/', {
            'username': 'sneaky', 'password': 'secret123', 'role': 'admin',
        })
        self.assertEqual(res.status_code, 400)

    def test_users_only_see_their_own_orders(self):
        provider = User.objects.create_user('p', password='x', role='provider')
        a = User.objects.create_user('a', password='x', role='customer')
        b = User.objects.create_user('b', password='x', role='customer')
        service = Service.objects.create(
            provider=provider, category=self.category, title='S', price=10, location='L')
        self.as_user(Token.objects.create(user=a).key)
        self.client.post('/api/orders/', {'service': service.id, 'address': 'A'})
        self.as_user(Token.objects.create(user=b).key)
        self.assertEqual(self.client.get('/api/orders/').data['count'], 0)
