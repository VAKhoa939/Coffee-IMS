from django.shortcuts import render
from django.db import IntegrityError
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework import status, viewsets
from rest_framework.exceptions import NotFound, ValidationError as DRFValidationError
from rest_framework.permissions import IsAuthenticated

from typing import List

from .serializers import (UserSerializer, CompanyOwnerSerializer, 
                          AdminSerializer, ManagerSerializer, 
                          LocationSerializer)
from .models import CompanyOwner, Admin, Manager, Location
from .types import UserType
from .business.user_service import create_user, update_user
    
# --- Location endpoint ---
class LocationViewSet(viewsets.ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    #permission_classes = [IsAuthenticated]

# --- Dedicated endpoints for each user type (for browsable API forms) ---
class CompanyOwnerViewSet(viewsets.ModelViewSet):
    queryset = CompanyOwner.objects.all()
    serializer_class = CompanyOwnerSerializer

class AdminViewSet(viewsets.ModelViewSet):
    queryset = Admin.objects.all()
    serializer_class = AdminSerializer

class ManagerViewSet(viewsets.ModelViewSet):
    queryset = Manager.objects.all()
    serializer_class = ManagerSerializer

# --- Unified User endpoint ---
class UserViewSet(viewsets.ViewSet):
    """
    Unified CRUD endpoint for all user types
    """
    #permission_classes = [IsAuthenticated]

    def list(self, request: Request) -> Response:
        users: List[UserType] = (list(CompanyOwner.objects.all()) 
                                 + list(Admin.objects.all()) 
                                 + list(Manager.objects.all())
                                 )
        serializer = UserSerializer(users, many=True, context={'request': request})
        return Response(serializer.data)
    
    def create(self, request: Request) -> Response:
        serializer = UserSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        user_type: str = serializer.validated_data.pop('user_type')
        try:
            user = create_user(user_type, serializer.validated_data)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except DjangoValidationError as e:
            raise DRFValidationError({'detail': e.message})

        response_serializer = UserSerializer(user, context={'request': request})
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    def _get_user(self, pk: str) -> UserType:
        for model in (CompanyOwner, Admin, Manager):
            try:
                return model.objects.get(pk=pk)
            except model.DoesNotExist:
                continue
        raise NotFound('User not found.')
    
    def retrieve(self, request: Request, pk: str) -> Response:
        user = self._get_user(pk)
        serializer = UserSerializer(user, context={'request': request})
        return Response(serializer.data)
    
    def update(self, request: Request, pk: str) -> Response:
        user = self._get_user(pk)
        serializer = UserSerializer(data=request.data, partial=False, context={'request': request})
        serializer.is_valid(raise_exception=True)

        user_type: str = serializer.validated_data.pop('user_type')
        try:
            user = update_user(user, user_type, serializer.validated_data)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Location.DoesNotExist:
            return Response({'detail': 'Location_id does not exist.'}, status=status.HTTP_400_BAD_REQUEST)
        except IntegrityError:
            return Response({'detail':'Database conflict while updating user.'}, status=status.HTTP_409_CONFLICT)
        except Exception as e:
            return Response({'detail': 'Unexpected server error.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        response_serializer = UserSerializer(user, context={'request': request})
        return Response(response_serializer.data, status=status.HTTP_200_OK)
    
    def partial_update(self, request: Request, pk: str) -> Response:
        user = self._get_user(pk)
        serializer = UserSerializer(data=request.data, partial=True, context={'request': request})
        serializer.is_valid(raise_exception=True)

        user_type: str = serializer.validated_data.pop('user_type')
        try:
            user = update_user(user, user_type, serializer.validated_data)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Location.DoesNotExist:
            return Response({'detail': 'Location_id does not exist.'}, status=status.HTTP_400_BAD_REQUEST)
        except IntegrityError:
            return Response({'detail':'Database conflict while updating user.'}, status=status.HTTP_409_CONFLICT)
        except Exception as e:
            return Response({'detail': 'Unexpected server error.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        response_serializer = UserSerializer(user, context={'request': request})
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request: Request, pk: str) -> Response:
        user = self._get_user(pk)
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
