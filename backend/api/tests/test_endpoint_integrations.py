from django.test import TestCase
from ..models import Location, CompanyOwner, Admin, Manager
from rest_framework.test import APIClient
from rest_framework import status
from django.urls import reverse
from uuid import uuid4

class LocationIntegrationTests(TestCase):
    def setUp(self):
        self.store_branch = Location.objects.create(
            location_index=20,
            address='A',
            maintenance_cost=2222.22
        )
        self.warehouse = Location.objects.create(
            location_index=-20,
            address='B',
            maintenance_cost=2222.22
        )

    def test_list_locations_including_setup(self):
        url = reverse('location-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        location_indice = [location['location_index'] for location in response.data]
        self.assertIn(self.store_branch.location_index, location_indice)
        self.assertIn(self.warehouse.location_index, location_indice)
        location_names = [location['location_name'] for location in response.data]
        self.assertIn('Store Branch 20', location_names)
        self.assertIn('Warehouse 20', location_names)

class UserIntegrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.location1 = Location.objects.create(
            location_index=20,
            address='A',
            maintenance_cost=2222.22
        )
        self.location2 = Location.objects.create(
            location_index=21,
            address='B',
            maintenance_cost=3333.33
        )
        self.location3 = Location.objects.create(
            location_index=22,
            address='C',
            maintenance_cost=4444.44
        )
        self.owner = CompanyOwner.objects.create_user(
            email='owner@gmail.com',
            username='owner',
            password='testpass'
        )
        self.admin = Admin.objects.create_user(
            email='admin@gmail.com',
            username='admin',
            password='testpass',
            initial_salary=3000.00,
            current_salary=3100.00,
            phone_number='01111111111'
        )
        self.manager = Manager.objects.create_user(
            email='manager@gmail.com',
            username='manager',
            password='testpass',
            initial_salary=4000.00,
            current_salary=4100.00,
            phone_number='02222222222',
            location=self.location1
        )
        self.soon_retired_manager = Manager.objects.create_user(
            email='soon_retired_manager@gmail.com',
            username='soon_retired_manager',
            password='testpass',
            initial_salary=4000.00,
            current_salary=4100.00,
            phone_number='02222222222',
            location=self.location3
        )

    def test_list_users_includes_setup_users(self):
        url = reverse('user-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        emails = [user['email'] for user in response.data]
        self.assertIn(self.owner.email, emails)
        self.assertIn(self.admin.email, emails)
        self.assertIn(self.manager.email, emails)

    def test_retrieve_owner_details(self):
        url = reverse('user-detail', args=[str(self.owner.id)])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], self.owner.email)
        self.assertEqual(response.data['user_type'], CompanyOwner.__name__)

    def test_retrieve_admin_details(self):
        url = reverse('user-detail', args=[str(self.admin.id)])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], self.admin.email)
        self.assertEqual(response.data['user_type'], Admin.__name__)

    def test_retrieve_manager_details(self):
        url = reverse('user-detail', args=[str(self.manager.id)])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], self.manager.email)
        self.assertEqual(response.data['user_type'], Manager.__name__)
        self.assertEqual(response.data['location']['id'], str(self.manager.location.id))

    def test_retrieve_nonexistent_user(self):
        url = reverse('user-detail', args=[str(uuid4())])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_company_owner(self):
        url = reverse('user-list')
        data = {
            'email': 'new_owner@gmail.com',
            'username': 'newowner',
            'password': 'newpass',
            'user_type': 'CompanyOwner'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['email'], 'new_owner@gmail.com')
        self.assertEqual(response.data['user_type'], CompanyOwner.__name__)

    def test_create_company_owner_missing_required_field(self):
        url = reverse('user-list')
        data = {
            # 'email' is missing
            'username': 'newowner',
            'password': 'newpass',
            'user_type': 'CompanyOwner'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_admin_with_missing_optional_fields(self):
        url = reverse('user-list')
        data = {
            'email': 'new_admin@gmail.com',
            'username': 'newadmin',
            'password': 'newpass',
            'user_type': 'Admin',
            # Missing other fields
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['email'], 'new_admin@gmail.com')
        self.assertEqual(response.data['user_type'], Admin.__name__)

    def test_create_manager(self):
        url = reverse('user-list')
        data = {
            'email': 'new_manager@gmail.com',
            'username': 'newmanager',
            'password': 'newpass',
            'user_type': 'Manager',
            'location_id': self.location2.id
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['email'], 'new_manager@gmail.com')
        self.assertEqual(response.data['user_type'], Manager.__name__)
        self.assertEqual(response.data['location']['id'], str(self.location2.id))

    def test_partial_update_user_username(self):
        url = reverse('user-detail', args=[str(self.owner.id)])
        data = {
            'username': 'updatedowner',
            'user_type': 'CompanyOwner'
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'updatedowner')

    def test_partial_update_manager_location(self):
        url = reverse('user-detail', args=[str(self.manager.id)])
        data = {
            'location_id': str(self.location3.id),
            'user_type': 'Manager'
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['location']['id'], str(self.location3.id))
        self.soon_retired_manager.refresh_from_db()
        self.assertIsNone(self.soon_retired_manager.location)

    def test_partial_update_user_type_change_forbidden(self):
        url = reverse('user-detail', args=[str(self.owner.id)])
        data = {
            'user_type': 'Admin'
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    def test_partial_update_nonexistent_user(self):
        url = reverse('user-detail', args=[str(uuid4())])
        data = {
            'username': 'updatedowner',
            'user-type': 'CompanyOwner'
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_user_email(self):
        url = reverse('user-detail', args=[str(self.owner.id)])
        data = {
            'email': 'updatedowner@gmail.com',
            'username': 'owner',
            'user_type': 'CompanyOwner'
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'updatedowner@gmail.com')
        self.assertEqual(response.data['username'], 'owner')
        self.assertEqual(response.data['user_type'], CompanyOwner.__name__)
        self.assertNotIn('password', response.data)

    def test_update_nonexistent_user(self):
        url = reverse('user-detail', args=[str(uuid4())])
        data = {
            'email': 'updatedowner@gmail.com',
            'username': 'owner',
            'user_type': 'CompanyOwner'
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_user(self):
        url = reverse('user-detail', args=[str(self.manager.id)])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Manager.objects.filter(id=self.manager.id).exists())
    
    def test_delete_nonexistent_user(self):
        url = reverse('user-detail', args=[str(uuid4())])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
