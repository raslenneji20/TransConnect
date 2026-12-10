#convertion du+vers json
from rest_framework import serializers
from .models import Expedition
from django.utils import timezone
class ExpeditionSerializer(serializers.ModelSerializer):
    class Meta:
        model=Expedition
        fields='__all__'
        read_only_fields=['updated_at','created_at','reference','entreprise']
    def validate_date_souhaitee(self,value):
        if value < timezone.now().date():
            raise serializers.ValidationError("la date souhaite doit etre sup au date courant")
        return value

