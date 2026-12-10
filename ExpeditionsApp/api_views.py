from .models import Expedition
from .serializers import ExpeditionSerializer
from OffresApp.models import Offre
from OffresApp.serializers import OffreSerializer
from config.permissions import (
    IsChargeur,
    IsOwnerEntrepriseOrAdmin,
)
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset = Expedition.objects.all().order_by("-created_at")
    serializer_class = ExpeditionSerializer
    owner_field = "entreprise"

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsChargeur()]
        if self.action in ("update", "partial_update", "destroy", "offres"):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        queryset = Expedition.objects.all().order_by("-created_at")
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        if self.action in ("update", "partial_update", "destroy", "offres"):
            return queryset
        if user.is_platform_admin:
            return queryset
        if getattr(user, "role", None) == "chargeur":
            company = getattr(user, "entreprise", None)
            return queryset.filter(entreprise=company) if company else queryset.none()
        if getattr(user, "role", None) == "transporteur":
            return queryset.filter(statut="publiee")
        return queryset.none()

    def perform_create(self, serializer):
        serializer.save(entreprise=self.request.user.entreprise)

    @action(detail=True, methods=["get"])
    def offres(self, request, pk=None):
        expedition = self.get_object()
        offres = Offre.objects.filter(expedition=expedition).select_related(
            "entreprise", "vehicule"
        )
        serializer = OffreSerializer(offres, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

