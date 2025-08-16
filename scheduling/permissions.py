from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsOwnerOrStaff(BasePermission):
    """
    Object-level: patient who owns it OR any staff (doctors/staff/admin).
    """
    def has_object_permission(self, request, view, obj):
        if request.user and request.user.is_staff:
            return True
        return obj.patient_id == getattr(request.user, "id", None)

class IsDoctorStaff(BasePermission):
    """For doctor endpoints: must be staff and have a doctor_profile."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff and hasattr(request.user, "doctor_profile"))
