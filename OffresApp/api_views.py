from .models import Offre
from .serializers import OffreSerializer
from rest_framework import viewsets
class OffreViewSet(viewsets.ModelViewSet):
    queryset=Offre.objects.all().order_by('-created_at')
    serializer_class=OffreSerializer