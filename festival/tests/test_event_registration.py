from django.test import TestCase
from festival.models import Event
from festival.services import (
    calculate_event_quote,
    create_or_update_registration,
    confirm_registration_payment,
)

from .factories import EventScenariosMixin


class EventRegistrationTests(EventScenariosMixin, TestCase):

    def test_scenario_1_new_member_membership_only(self):
        """Un nuovo utente paga la tessera (10.50€), viene iscritto al Libro Soci e può fare check-in."""
        member, reg, quote = create_or_update_registration(self.event_membership_only, self.user_data)

        # Verifica normalizzazione dati e preventivo
        self.assertEqual(member.first_name, "Mario")
        self.assertEqual(member.provincia, "MO")
        self.assertEqual(quote['total_centesimi'], 1050)
        self.assertTrue(quote['requires_payment'])
        self.assertEqual(reg.status, 'pending')
        self.assertFalse(member.has_valid_membership(2027))

        # Simula pagamento confermato da Stripe
        confirm_registration_payment(reg)
        self.assertTrue(member.has_valid_membership(2027))
        self.assertEqual(reg.status, 'approved')

    def test_scenario_2_existing_member_free_second_event(self):
        """Chi è già socio nell'anno in corso non ripaga la tessera per un altro evento gratuito soci."""
        member, reg1, _ = create_or_update_registration(self.event_membership_only, self.user_data)
        confirm_registration_payment(reg1)

        # Creiamo un secondo evento gratuito riservato ai soci nello stesso anno 2027
        second_event = Event.objects.create(
            title="Secret Gig Autunno",
            slug="secret-gig-2027",
            year=2027,
            requires_membership=True,
            membership_price_centesimi=1050,
            requires_ticket=False,
        )

        _, reg2, quote2 = create_or_update_registration(second_event, self.user_data)
        self.assertEqual(quote2['total_centesimi'], 0)
        self.assertFalse(quote2['requires_payment'])
        self.assertEqual(reg2.status, 'approved')
        self.assertEqual(reg2.metodo_pagamento, 'free_member')

    def test_scenario_3_ticket_only_without_membership(self):
        """Evento con solo biglietto: l'utente paga 15€ ma non diventa socio APS."""
        member, reg, quote = create_or_update_registration(self.event_ticket_only, self.user_data)

        self.assertEqual(quote['total_centesimi'], 1500)
        self.assertFalse(quote['needs_membership'])
        self.assertTrue(quote['needs_ticket'])

        confirm_registration_payment(reg)
        self.assertEqual(reg.status, 'approved')
        # Verifica che NON sia stata creata una tessera socio nel Libro Soci
        self.assertFalse(member.has_valid_membership(2027))

    def test_scenario_4_combo_event_new_vs_existing_member(self):
        """Evento Tessera (10€) + Biglietto (12€): nuovo utente paga 22€, già socio paga solo 12€."""
        # 1. Utente non ancora socio: deve pagare 1000 + 1200 = 2200 centesimi
        quote_new = calculate_event_quote(self.event_combo, self.user_data['codice_fiscale'])
        self.assertEqual(quote_new['total_centesimi'], 2200)

        # 2. L'utente diventa socio al primo festival
        member, reg1, _ = create_or_update_registration(self.event_membership_only, self.user_data)
        confirm_registration_payment(reg1)

        # 3. Ora si iscrive all'evento combo: deve pagare solo il biglietto (1200 centesimi)
        quote_existing = calculate_event_quote(self.event_combo, member.codice_fiscale)
        self.assertTrue(quote_existing['already_member'])
        self.assertFalse(quote_existing['needs_membership'])
        self.assertEqual(quote_existing['total_centesimi'], 1200)
