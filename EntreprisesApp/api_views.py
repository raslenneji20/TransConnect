from .models import Entreprise
from .serializers import EntrepriseSerializer
from rest_framework import viewsets
class EntrepriseViewSet(viewsets.ModelViewSet):
    queryset=Entreprise.objects.all().order_by('-created_at')
    serializer_class=EntrepriseSerializer