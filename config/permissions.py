from rest_framework import permissions


class IsChargeur(permissions.BasePermission):
    message = "Réservé aux chargeurs."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == "chargeur"
        )


class IsTransporteur(permissions.BasePermission):
    message = "Réservé aux transporteurs."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == "transporteur"
        )


class IsOwnerEntrepriseOrAdmin(permissions.BasePermission):
    message = "Réservé aux propriétaires de l'entreprise ou aux administrateurs."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if getattr(user, "is_platform_admin", False):
            return True

        owner_field = getattr(view, "owner_field", "entreprise")
        owner = getattr(obj, owner_field, None)
        if owner is None:
            return False
        try:
            user_company = user.entreprise
        except AttributeError:
            user_company = None
        return user_company == owner
