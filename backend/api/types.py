from typing import Union
from .models import CompanyOwner, Admin, Manager

UserType = Union[CompanyOwner, Admin, Manager]