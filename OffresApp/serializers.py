#convertion du+vers json
from rest_framework import serializers
from .models import Offre

class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model=Offre
        fields='__all__'
        read_only_fields=['updated_at','created_at','entreprise']

    def validate(self, attrs):
        attrs = super().validate(attrs)
        request = self.context.get("request")
        vehicule = attrs.get("vehicule")
        if request and request.user.is_authenticated and vehicule:
            if vehicule.entreprise_id != getattr(request.user, "entreprise").pk:
                raise serializers.ValidationError({
                    "vehicule": "Le véhicule doit appartenir à votre entreprise."
                })
        return attrs

