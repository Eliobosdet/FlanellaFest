import json

from django.test import TestCase
from django.urls import reverse

from festival.models import Event, EventRegistration, Member, Membership


class ViewsIntegrationTests(TestCase):
    def setUp(self):
        self.event_2026, _ = Event.objects.update_or_create(
            slug="flanella-fest-3",
            defaults={
                'title': "Flanella Fest III",
                'year': 2026,
                'is_active': False,  # Evento concluso
                'requires_membership': True,
                'membership_price_centesimi': 1050,
            }
        )
        self.member = Member.objects.create(
            first_name="Luca",
            last_name="Bianchi",
            email="luca@example.com",
            phone="3339876543",
            codice_fiscale="BNCLCU95A01F257Z",
        )
        Membership.objects.create(member=self.member, year=2026, is_active=True)
        self.reg = EventRegistration.objects.create(
            event=self.event_2026,
            member=self.member,
            pagato=True,
            status='approved',
            include_membership=True,
            total_paid_centesimi=1050,
        )

    def test_register_view_shows_event_ended_when_inactive(self):
        """Se l'evento ha is_active=False, la pagina /register/ mostra event_ended.html."""
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'festival/event_ended.html')

    def test_check_qr_result_endpoint_json(self):
        """Lo scanner QR via POST JSON valida il socio e blocca il secondo passaggio."""
        url = reverse('check_qr_result')
        payload = json.dumps({'qr_data': str(self.member.unique_id)})

        # 1. Primo passaggio allo scanner -> Valido
        res1 = self.client.post(url, data=payload, content_type='application/json')
        data1 = res1.json()
        self.assertTrue(data1['valid'])
        self.assertEqual(data1['name'], "Luca Bianchi")

        # 2. Secondo passaggio allo scanner -> Già entrato (Falso)
        res2 = self.client.post(url, data=payload, content_type='application/json')
        data2 = res2.json()
        self.assertFalse(data2['valid'])
