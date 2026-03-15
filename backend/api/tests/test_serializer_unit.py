from django.test import TestCase
from ..models import Location, CompanyOwner, Admin, Manager
from ..serializers import *

class LocationSerializerTests(TestCase):
    def test_location_serializer_valid(self):
        data = {
            'location_index': 1,
            'address': '123 Main St',
            'maintenance_cost': 1000.00
        }
        serializer = LocationSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        location = Location.objects.create(**serializer.validated_data)
        output = LocationSerializer(location).data
        self.assertEqual(output['location_index'], 1)
        self.assertEqual(output['location_name'], 'Store Branch 1')
        self.assertEqual(output['manager_id'], None)

class UserSerializerTests(TestCase):
    def setUp(self):
        self.location = Location.objects.create(
            location_index=1,
            address='Test Address',
            maintenance_cost=100.00
        )

    def test_company_owner_serializer_valid(self):
        data = {
            'email': 'owner@gmail.com',
            'username': 'owner',
            'password': '123'
        }
        serializer = CompanyOwnerSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        data = serializer.validated_data
        self.assertEqual(data['email'], 'owner@gmail.com')

    def test_company_owner_serializer_missing_required_field(self):
        data = {
            'email': 'owner@gmail.com',
            #'username' is missing
            'password': '123'
        }
        serializer = CompanyOwnerSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)

    def test_admin_serializer_valid(self):
        data = {
            'email': 'admin@gmail.com',
            'username': 'admin',
            'password': '123',
            'initial_salary': 1000.00,
            'current_salary': 1100.00,
            'phone_number': '01234567890'
        }
        serializer = AdminSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        data = serializer.validated_data
        self.assertEqual(data['phone_number'], '01234567890')

    def test_admin_serializer_missing_optional_field(self):
        data = {
            'email': 'admin@gmail.com',
            'username': 'admin',
            'password': '123',
            'initial_salary': 1000.00,
            # 'current_salary' missing
            'phone_number': '01234567890'
        }
        serializer = AdminSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_manager_serializer_valid(self):
        data = {
            'email': 'manager@gmail.com',
            'username': 'manager',
            'password': 'pw',
            'initial_salary': 2000.00,
            'current_salary': 2100.00,
            'phone_number': '09876543210',
            'location_id': str(self.location.id)
        }
        serializer = ManagerSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_user_serializer_manager(self):
        user = Manager.objects.create_user(
            email='manager@gmail.com',
            username='manager',
            password='testpass',
            location_id=str(self.location.id)
        )
        serializer = UserSerializer(user)
        self.assertEqual(serializer.data['email'], user.email)
        self.assertEqual(serializer.data['user_type'], Manager.__name__)
