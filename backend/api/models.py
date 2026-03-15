import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from typing import Optional

class Location(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    location_index = models.IntegerField(unique=True)
    address = models.CharField(max_length=200)
    maintenance_cost = models.DecimalField(max_digits=10, decimal_places=2)
    manager_id: Optional[uuid.UUID]  # type hint for IDE only

    def __str__(self):
        if self.location_index > 0:
            return f'Store Branch {self.location_index}'
        return f'Warehouse {abs(self.location_index)}'

class Supplier(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company_name = models.CharField(max_length=100, unique=True)
    owner_name = models.CharField(max_length=100, null=True, blank=True)
    contract_start_date = models.DateField(auto_created=True, editable=False)
    contract_end_date = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=11, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    address = models.CharField(max_length=200, null=True, blank=True)

# Custom user extending Django's built-in AbstractUser
class UserBase(AbstractUser):
    """
    Extends Django's default user model.
    Adds a UUID primary key and enforces unique email.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)

    username = models.CharField(
        max_length=150,
        unique=True,
        help_text='Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.',
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']  # still need username for Django admin unless you remove it

    class Meta:
        db_table = 'auth_user'  # reuse the default table name if you want compatibility
        verbose_name = 'user'
        verbose_name_plural = 'users'

    def __str__(self):
        return f"{self.username} ({self.email})"


# Abstract base for accounts with salaries & phone
class NormalAccountBase(UserBase):
    initial_salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    current_salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    phone_number = models.CharField(max_length=11, null=True, blank=True)

    class Meta:
        abstract = True


class CompanyOwner(UserBase):
    class Meta:
        db_table = 'company_owner'


class Admin(NormalAccountBase):
    class Meta:
        db_table = 'admin'


class Manager(NormalAccountBase):
    location = models.OneToOneField(Location, on_delete=models.SET_NULL, 
                                    related_name='manager', null=True, blank=True)

    class Meta:
        db_table = 'manager'
