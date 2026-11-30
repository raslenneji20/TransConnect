from .models import Expedition
from .serializers import ExpeditionSerializer
from rest_framework import viewsets
class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset=Expedition.objects.all().order_by('-created_at')
    serializer_class=ExpeditionSerializer
    

