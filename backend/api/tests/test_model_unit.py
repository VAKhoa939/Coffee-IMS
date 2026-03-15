from django.test import TestCase
from ..models import Location, CompanyOwner, Admin, Manager

class ModelUnitTests(TestCase):
    def setUp(self):
        self.location = Location.objects.create(
            location_index=1,
            address="123 Main St",
            maintenance_cost=1000.00
        )
        self.owner = CompanyOwner.objects.create_user(
            email="owner@gmail.com",
            username="owneruser",
            password="testpass"
        )
        self.admin = Admin.objects.create_user(
            email="admin@gmail.com",
            username="adminuser",
            password="testpass",
            initial_salary=1000.00,
            current_salary=1100.00,
            phone_number="01234567890"
        )
        self.manager = Manager.objects.create_user(
            email="manager@gmail.com",
            username="manageruser",
            password="testpass",
            initial_salary=2000.00,
            current_salary=2100.00,
            phone_number="09876543210",
            location=self.location
        )

    def test_location_created(self):
        loc = Location.objects.get(location_index=1)
        self.assertEqual(loc.address, "123 Main St")
        self.assertEqual(float(loc.maintenance_cost), 1000.00)

    def test_company_owner_created(self):
        owner = CompanyOwner.objects.get(email="owner@gmail.com")
        self.assertEqual(owner.username, "owneruser")
        self.assertTrue(owner.check_password("testpass"))

    def test_admin_created(self):
        admin = Admin.objects.get(email="admin@gmail.com")
        self.assertEqual(admin.initial_salary, 1000.00)
        self.assertEqual(admin.phone_number, "01234567890")

    def test_manager_created(self):
        manager = Manager.objects.get(email="manager@gmail.com")
        self.assertEqual(manager.location, self.location)
        self.assertEqual(manager.current_salary, 2100.00)
        