from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from EntreprisesApp.models import Entreprise
from .models import Expedition


class ExpeditionAPIPermissionTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user_a = User.objects.create_user(
            username="chargeur-a",
            password="test-pass",
            email="chargeur-a@gmail.com",
            role=User.Role.CHARGEUR,
        )
        self.user_b = User.objects.create_user(
            username="chargeur-b",
            password="test-pass",
            email="chargeur-b@gmail.com",
            role=User.Role.CHARGEUR,
        )
        self.transporteur = User.objects.create_user(
            username="transporteur-a",
            password="test-pass",
            email="transporteur-a@gmail.com",
            role=User.Role.TRANSPORTEUR,
        )
        self.company_a = Entreprise.objects.create(
            raison_sociale="Entreprise A",
            matricule_fiscale="1234567/A/B/C/123",
            adresse="Adresse valide de l'entreprise A",
            type_entreprise="chargeur",
            gerant=self.user_a,
        )
        self.company_b = Entreprise.objects.create(
            raison_sociale="Entreprise B",
            matricule_fiscale="1234568/A/B/C/123",
            adresse="Adresse valide de l'entreprise B",
            type_entreprise="chargeur",
            gerant=self.user_b,
        )
        Entreprise.objects.create(
            raison_sociale="Transporteur A",
            matricule_fiscale="1234569/A/B/C/123",
            adresse="Adresse valide du transporteur A",
            type_entreprise="transporteur",
            gerant=self.transporteur,
        )
        self.expedition_a = Expedition.objects.create(
            ville_depart="Tunis",
            ville_arrive="Sousse",
            poids_kg="100",
            date_souhaitee=timezone.now().date() + timedelta(days=1),
            description="Test",
            entreprise=self.company_a,
        )
        self.expedition_b = Expedition.objects.create(
            ville_depart="Sfax",
            ville_arrive="Gabes",
            poids_kg="100",
            date_souhaitee=timezone.now().date() + timedelta(days=2),
            description="Test",
            entreprise=self.company_b,
        )

    def payload(self):
        return {
            "ville_depart": "Nabeul",
            "ville_arrive": "Bizerte",
            "poids_kg": "150",
            "date_souhaitee": str(timezone.now().date() + timedelta(days=3)),
            "description": "Nouvelle expédition",
            "entreprise": self.company_b.pk,
        }

    def test_transporteur_cannot_create_expedition(self):
        self.client.force_authenticate(self.transporteur)
        response = self.client.post("/api/expeditions/", self.payload(), format="json")
        self.assertEqual(response.status_code, 403)

    def test_chargeur_create_uses_authenticated_company(self):
        self.client.force_authenticate(self.user_a)
        response = self.client.post("/api/expeditions/", self.payload(), format="json")
        self.assertEqual(response.status_code, 201)
        expedition = Expedition.objects.get(pk=response.data["id"])
        self.assertEqual(expedition.entreprise, self.company_a)

    def test_chargeur_cannot_modify_other_company_expedition(self):
        self.client.force_authenticate(self.user_a)
        response = self.client.patch(
            f"/api/expeditions/{self.expedition_b.pk}/",
            {"description": "Interdit"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
