from datetime import date

from festival.models import Event


class EventScenariosMixin:
    def setUp(self):
        self.user_data = {
            'first_name': 'mario',
            'last_name': 'rossi',
            'email': 'mario.rossi@example.com',
            'phone': '3331234567',
            'data_di_nascita': date(1998, 5, 20),
            'luogo_di_nascita': 'modena',
            'codice_fiscale': 'rssmra98e20f257x',
            'indirizzo': 'Via Emilia 10',
            'citta': 'modena',
            'provincia': 'mo',
            'cap': '41121',
            'accetta_statuto': True,
            'accetta_privacy': True,
        }

        self.event_membership_only = Event.objects.create(
            title="Flanella Fest IV",
            slug="flanella-fest-4",
            year=2027,
            is_active=True,
            requires_membership=True,
            membership_price_centesimi=1050,
            requires_ticket=False,
            ticket_price_centesimi=0,
        )
        self.event_ticket_only = Event.objects.create(
            title="Concerto Estivo",
            slug="concerto-estivo",
            year=2027,
            is_active=True,
            requires_membership=False,
            membership_price_centesimi=0,
            requires_ticket=True,
            ticket_price_centesimi=1500,
        )
        self.event_combo = Event.objects.create(
            title="Festival Invernale",
            slug="festival-invernale",
            year=2027,
            is_active=True,
            requires_membership=True,
            membership_price_centesimi=1000,
            requires_ticket=True,
            ticket_price_centesimi=1200,
        )
