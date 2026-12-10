from .models import Vehicule
from .serializers import VehiculeSerializer
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from config.permissions import IsOwnerEntrepriseOrAdmin, IsTransporteur


class VehiculeViewSet(viewsets.ModelViewSet):
    queryset = Vehicule.objects.all().order_by("-created_at")
    serializer_class = VehiculeSerializer
    owner_field = "entreprise"

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsTransporteur()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        queryset = Vehicule.objects.all().order_by("-created_at")
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        if self.action in ("update", "partial_update", "destroy"):
            return queryset
        if user.is_platform_admin:
            return queryset
        if getattr(user, "role", None) == "transporteur":
            company = getattr(user, "entreprise", None)
            return queryset.filter(entreprise=company) if company else queryset.none()
        return queryset

    def perform_create(self, serializer):
        serializer.save(entreprise=self.request.user.entreprise)