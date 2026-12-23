from django.test import TestCase

from festival.forms import EventRegistrationForm
from festival.services import confirm_registration_payment, create_or_update_registration

from .factories import EventScenariosMixin


class EventRegistrationFormTests(EventScenariosMixin, TestCase):
    def test_form_blocks_duplicate_on_same_event_but_allows_new_event(self):
        """Il form blocca chi è già iscritto allo stesso evento, ma permette ai vecchi soci di iscriversi a un nuovo evento."""
        # 1. L'utente si iscrive e paga per il primo evento
        member, reg, _ = create_or_update_registration(self.event_membership_only, self.user_data)
        confirm_registration_payment(reg)

        # 2. Riprova a compilare il form per lo STESSO evento -> Deve essere bloccato
        form_same_event = EventRegistrationForm(data=self.user_data, event=self.event_membership_only)
        self.assertFalse(form_same_event.is_valid())
        self.assertIn('codice_fiscale', form_same_event.errors)

        # 3. Compila il form per un NUOVO evento (es. Concerto Estivo solo biglietto) -> Deve passare
        minimal_ticket_data = {
            'first_name': 'Mario',
            'last_name': 'Rossi',
            'email': 'mario.rossi@example.com',
            'phone': '3331234567',
            'codice_fiscale': 'RSSMRA98E20F257X',
            'accetta_privacy': True,
        }
        form_ticket_event = EventRegistrationForm(data=minimal_ticket_data, event=self.event_ticket_only)
        self.assertTrue(form_ticket_event.is_valid())
