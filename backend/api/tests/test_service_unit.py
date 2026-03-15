from django.test import TestCase
from ..models import Location, CompanyOwner, Admin, Manager
from ..serializers import CompanyOwnerSerializer, AdminSerializer, ManagerSerializer, UserSerializer
from ..business.user_service import create_user, update_user

class UserServiceUnitTests(TestCase):
    def setUp(self):
        self.location = Location.objects.create(
            location_index=99,
            address='Test Address',
            maintenance_cost=999.99
        )

    def test_create_company_owner(self):
        data = {
            'email': 'owner@gmail.com',
            'username': 'owner',
            'password': '123'
        }
        user = create_user(CompanyOwner.__name__, data)
        self.assertIsInstance(user, CompanyOwner)
        self.assertEqual(user.email, 'owner@gmail.com')

    def test_create_admin(self):
        data = {
            'email': 'admin@gmail.com',
            'username': 'admin',
            'password': '123',
            'initial_salary': 100.0,
            'current_salary': 110.0,
            'phone_number': '01234567890'
        }
        user = create_user(Admin.__name__, data)
        self.assertIsInstance(user, Admin)
        self.assertEqual(user.initial_salary, 100.0)

    def test_create_manager(self):
        data = {
            'email': 'manager@gmail.com',
            'username': 'manager',
            'password': '123',
            'initial_salary': 200.0,
            'current_salary': 210.0,
            'phone_number': '09876543210',
            'location_id': str(self.location.id)
        }
        user = create_user(Manager.__name__, data)
        self.assertIsInstance(user, Manager)
        self.assertEqual(user.location, self.location)

    def test_create_manager_missing_location(self):
        data = {
            'email': 'manager2@gmail.com',
            'username': 'manager2',
            'password': '123',
            'initial_salary': 200.0,
            'current_salary': 210.0,
            'phone_number': '09876543210'
        }
        user = create_user(Manager.__name__, data)
        self.assertIsInstance(user, Manager)
        self.assertEqual(user.location, None)

    def test_update_user_fields(self):
        owner = CompanyOwner.objects.create(
            email='update@gmail.com',
            username='owner',
            password='123'
        )
        updated = update_user(owner, CompanyOwner.__name__, {'username': 'updatedowner'})
        self.assertEqual(updated.username, 'updatedowner')

    def test_update_manager_location(self):
        manager = Manager.objects.create(
            email='updatemanager@gmail.com',
            username='updatemanager',
            password='123',
            initial_salary=100,
            current_salary=100,
            phone_number='00000000000',
            location=self.location
        )
        new_location = Location.objects.create(
            location_index=100,
            address='New Address',
            maintenance_cost=1000.00
        )
        updated = update_user(manager, Manager.__name__, {'location_id': str(new_location.id)})
        self.assertEqual(updated.location, new_location)

    def test_update_user_type_change_forbidden(self):
        '''
        Change of username is stopped during user type change.
        '''
        owner = CompanyOwner.objects.create(
            email='forbid@gmail.com',
            username='forbidowner',
            password='123'
        )
        with self.assertRaises(ValueError):
            update_user(owner, Admin.__name__, {'username': 'shouldfail'})
            