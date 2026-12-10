from .models import Offre
from .serializers import OffreSerializer
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from config.permissions import IsOwnerEntrepriseOrAdmin, IsTransporteur


class OffreViewSet(viewsets.ModelViewSet):
    queryset = Offre.objects.all().order_by("-created_at")
    serializer_class = OffreSerializer
    owner_field = "entreprise"

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsTransporteur()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        queryset = Offre.objects.all().order_by("-created_at")
        if not user.is_authenticated:
            return queryset.none()
        if self.action in ("update", "partial_update", "destroy"):
            return queryset
        if user.is_platform_admin:
            return queryset
        if getattr(user, "role", None) == "transporteur":
            company = getattr(user, "entreprise", None)
            return queryset.filter(entreprise=company) if company else queryset.none()
        if getattr(user, "role", None) == "chargeur":
            company = getattr(user, "entreprise", None)
            return (
                queryset.filter(expedition__entreprise=company)
                if company
                else queryset.none()
            )
        return queryset.none()

    def perform_create(self, serializer):
        serializer.save(entreprise=self.request.user.entreprise)