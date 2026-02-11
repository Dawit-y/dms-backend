# permissions.py
from rest_framework.permissions import DjangoModelPermissions


class FullDjangoModelPermissions(DjangoModelPermissions):
    def __init__(self):
        # We extend the perms_map to include the 'view' permission for GET requests
        self.perms_map["GET"] = ["%(app_label)s.view_%(model_name)s"]
        super().__init__()
