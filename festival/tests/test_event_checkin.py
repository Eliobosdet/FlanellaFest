from django.test import TestCase

from festival.services import (
    confirm_registration_payment,
    create_or_update_registration,
    verify_and_checkin_qr,
)

from .factories import EventScenariosMixin


class EventCheckinTests(EventScenariosMixin, TestCase):
    def test_qr_checkin_and_anti_passback(self):
        """Verifica che il QR code permetta il primo ingresso e blocchi il secondo tentativo."""
        member, reg, _ = create_or_update_registration(self.event_membership_only, self.user_data)

        # Prima del pagamento: QR rifiutato
        res_unpaid = verify_and_checkin_qr(str(member.unique_id), self.event_membership_only)
        self.assertFalse(res_unpaid['valid'])
        self.assertEqual(res_unpaid['code'], 'NO_MEMBERSHIP')

        # Dopo il pagamento: Primo check-in valido
        confirm_registration_payment(reg)
        res_ok = verify_and_checkin_qr(str(member.unique_id), self.event_membership_only)
        self.assertTrue(res_ok['valid'])
        self.assertEqual(res_ok['code'], 'CHECKED_IN')

        # Secondo tentativo con lo stesso QR: Bloccato
        res_duplicate = verify_and_checkin_qr(str(member.unique_id), self.event_membership_only)
        self.assertFalse(res_duplicate['valid'])
        self.assertEqual(res_duplicate['code'], 'ALREADY_CHECKED_IN')
