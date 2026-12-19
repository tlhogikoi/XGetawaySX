from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import User
from .models import OrganisedTrip, TripRegistration


class OrganisedTripApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.traveller = User.objects.create_user(
            email="solo@example.com", password="Strong-passphrase-2026!"
        )
        self.other = User.objects.create_user(
            email="second@example.com", password="Strong-passphrase-2026!"
        )
        tomorrow = timezone.localdate() + timedelta(days=1)
        self.trip = OrganisedTrip.objects.create(
            title="Drakensberg Circle Weekend",
            slug="drakensberg-circle-weekend",
            tagline="Come curious. Leave connected.",
            description="A guided group weekend in the mountains.",
            destination="Drakensberg",
            province="KwaZulu-Natal",
            start_date=tomorrow + timedelta(days=20),
            end_date=tomorrow + timedelta(days=22),
            price_per_person="2450.00",
            currency="ZAR",
            capacity=8,
            minimum_group_size=2,
            registration_deadline=tomorrow + timedelta(days=10),
            is_published=True,
            registration_open=True,
        )

    def test_public_listing_exposes_trip_capacity_but_no_traveller_identity(self):
        TripRegistration.objects.create(
            trip=self.trip, traveller=self.other, party_size=2,
            introduction="I enjoy hiking.", interests="hiking, photography",
        )
        response = self.client.get("/api/v1/partners/organised-trips/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["travellers_joined"], 2)
        self.assertEqual(response.data[0]["spaces_remaining"], 6)
        self.assertNotIn("registrations", response.data[0])
        self.assertNotIn("introduction", response.data[0])

    def test_customer_can_request_a_solo_place_and_private_registration(self):
        self.client.force_authenticate(user=self.traveller)
        response = self.client.post(
            "/api/v1/partners/organised-trips/registrations/",
            {"trip_id": self.trip.pk, "party_size": 1, "interests": "culture, food"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], TripRegistration.Status.REQUESTED)
        self.assertEqual(response.data["party_size"], 1)
        self.assertEqual(len(self.client.get("/api/v1/partners/organised-trips/registrations/").data), 1)

    def test_registration_rejects_capacity_overflow(self):
        TripRegistration.objects.create(
            trip=self.trip, traveller=self.other, party_size=7,
        )
        self.client.force_authenticate(user=self.traveller)
        response = self.client.post(
            "/api/v1/partners/organised-trips/registrations/",
            {"trip_id": self.trip.pk, "party_size": 2},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("party_size", response.data)

    def test_customer_cannot_view_another_travellers_registration(self):
        registration = TripRegistration.objects.create(
            trip=self.trip, traveller=self.other, party_size=1,
        )
        self.client.force_authenticate(user=self.traveller)
        response = self.client.delete(
            f"/api/v1/partners/organised-trips/registrations/{registration.pk}/"
        )
        self.assertEqual(response.status_code, 404)
        registration.refresh_from_db()
        self.assertEqual(registration.status, TripRegistration.Status.REQUESTED)

    def test_closed_trip_rejects_registration(self):
        self.trip.registration_open = False
        self.trip.save(update_fields=["registration_open"])
        self.client.force_authenticate(user=self.traveller)
        response = self.client.post(
            "/api/v1/partners/organised-trips/registrations/",
            {"trip_id": self.trip.pk, "party_size": 1},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
