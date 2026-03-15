from rest_framework import serializers
from .models import CompanyOwner, Admin, Manager, Location
from .types import UserType
from .business.user_service import create_user, update_user
from typing import Any, Dict

# --- Concrete serializers ---
class LocationSerializer(serializers.ModelSerializer):
    location_name = serializers.SerializerMethodField()

    class Meta:
        model = Location
        fields = ['id', 'location_index', 'address', 'maintenance_cost', 'location_name']

    def get_location_name(self, obj: Location) -> str:
        if obj.location_index > 0:
            return f'Store Branch {obj.location_index}'
        return f'Warehouse {abs(obj.location_index)}'

class CompanyOwnerSerializer(serializers.ModelSerializer):
    user_type = serializers.SerializerMethodField(read_only=True)
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = CompanyOwner
        fields = ['id', 'email', 'username', 'password', 'user_type']
    
    def get_user_type(self, obj: CompanyOwner) -> str:
        return CompanyOwner.__name__

class AdminSerializer(serializers.ModelSerializer):
    user_type = serializers.SerializerMethodField(read_only=True)
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = Admin
        fields = ['id', 'email', 'username', 'password',
                  'initial_salary', 'current_salary', 'phone_number',
                  'user_type'
                  ]
    
    def get_user_type(self, obj: Admin) -> str:
        return Admin.__name__

class ManagerSerializer(serializers.ModelSerializer):
    user_type = serializers.SerializerMethodField(read_only=True)
    password = serializers.CharField(write_only=True, required=True)

    location_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    location = LocationSerializer(read_only=True, required=False, allow_null=True)

    class Meta:
        model = Manager
        fields = ['id', 'email', 'username', 'password',
                  'initial_salary', 'current_salary', 'phone_number',
                  'location_id', 'location', 'user_type'
                  ]
    
    def get_user_type(self, obj: Manager) -> str:
        return Manager.__name__

# --- Unified serializer ---
class UserSerializer(serializers.Serializer):
    """
    Unified wrapper serializer for CompanyOwner, Admin, Manager.
    Used in /users/ endpoint.
    """
    id = serializers.UUIDField(read_only=True)
    email = serializers.EmailField(required=True)
    username = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=False)
    initial_salary = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)
    current_salary = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)
    phone_number = serializers.CharField(max_length=11, required=False, allow_null=True)

    location_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    user_type = serializers.ChoiceField(choices=[CompanyOwner.__name__, 
                                                 Admin.__name__, 
                                                 Manager.__name__
                                                 ])
    links = serializers.SerializerMethodField()

    def to_representation(self, instance) -> Dict[str, Any]:
        """Pick correct serializer for outgoing data"""
        if isinstance(instance, CompanyOwner):
            return CompanyOwnerSerializer(instance).data
        elif isinstance(instance, Admin):
            return AdminSerializer(instance).data
        elif isinstance(instance, Manager):
            return ManagerSerializer(instance).data
        return super().to_representation(instance)
    
    def get_links(self, obj: Any) -> Dict[str, str]:
        request = self.context.get('request')
        return {
            "companyowners": request.build_absolute_uri("/companyowners/"),
            "admins": request.build_absolute_uri("/admins/"),
            "managers": request.build_absolute_uri("/managers/"),
        }