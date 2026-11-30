#convertion du+vers json
from rest_framework import serializers
from .models import Offre

class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model=Offre
        fields='__all__'
        read_only_fields=['updated_at','created_at']

