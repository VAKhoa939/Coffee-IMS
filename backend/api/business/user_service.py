from ..models import CompanyOwner, Admin, Manager, Location
from typing import Dict, Any, Optional, cast
from ..types import UserType
from django.core.exceptions import ValidationError
from django.db import transaction

def create_user(user_type: str, validated_data: Dict[str, Any]) -> UserType:
    """
    Factory function to create user instance.
    For Manager: if a location_id is provided and that location already has a manager,
    it will raise an error.
    """
    password: str = validated_data.pop("password")

    if user_type == CompanyOwner.__name__:
        user = CompanyOwner(**validated_data)

    elif user_type == Admin.__name__:
        user = Admin(**validated_data)

    elif user_type == Manager.__name__:
        location_id: Optional[str] = validated_data.pop('location_id', None)
        location: Optional[Location] = None
        if location_id:
            location = Location.objects.get(id=location_id)
            if location.manager_id is not None:
                raise ValidationError(f'Location {location.id} already has a manager assigned.')
        user = Manager(location=location, **validated_data)

    else:
        raise ValueError(f'Unknown user type: {user_type}')
    
    user.set_password(password)
    user.save()
    return user

def update_user(user: UserType, user_type: Optional[str], validated_data: Dict[str, Any]) -> UserType:
    """
    Updates an existing user.
    For Managers: if reassigning to a Location that already has a manager,
    the current manager will be unassigned and replaced by this user.
    Wrapped in a transaction for atomicity.
    """
    if user_type and user_type != user.__class__.__name__:
        raise ValueError('User type cannot be changed during update.')
    
    password: Optional[str] = validated_data.pop("password", None)
    
    if isinstance(user, Manager):
        location_id: Optional[str] = validated_data.pop('location_id', None)
        if location_id is not None:
            with transaction.atomic():
                if location_id == '': # Clear location if empty string is provided
                    user.location = None
                else:
                    location = Location.objects.select_for_update().get(id=location_id)

                    if location.manager_id is not None and location.manager_id != user.id:
                        old_manager: Manager = Manager.objects.select_for_update().get(id=location.manager_id)
                        old_manager.location = None
                        old_manager.save()

                    user.location = location
    
    for field, value in validated_data.items():
        setattr(user, field, value)

    if password is not None:
        user.set_password(password)
        
    user.save()
    return user