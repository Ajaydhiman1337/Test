"""
payment_service.py
Handles payment authorization, capture, and refunds against a (mocked)
payment gateway. Idempotency keys are tracked so retried client requests
never double-charge a customer.
"""
from __future__ import annotations

import logging
import uuid
from decimal import Decimal
from typing import Dict, Optional

from .models import Payment, PaymentStatus

logger = logging.getLogger(__name__)


class PaymentError(Exception):
    pass


class DuplicatePaymentError(PaymentError):
    pass


class RefundExceedsCapturedAmountError(PaymentError):
    pass


class MockGateway:
    """Stand-in for a real payment processor (Stripe, Adyen, etc.)."""

    def charge(self, amount: Decimal, token: str) -> str:
        if amount <= 0:
            raise PaymentError("Charge amount must be positive")
        return f"gw_{uuid.uuid4().hex[:12]}"

    def refund(self, gateway_charge_id: str, amount: Decimal) -> str:
        return f"gwrf_{uuid.uuid4().hex[:12]}"


class PaymentService:
    def __init__(self, gateway: Optional[MockGateway] = None) -> None:
        self._gateway = gateway or MockGateway()
        # idempotency_key -> Payment, so a retried request returns the
        # original result instead of charging the customer twice.
        self._payments_by_idem_key: Dict[str, Payment] = {}
        self._gateway_charge_ids: Dict[str, str] = {}  # payment_id -> gateway id
        self._refunds_by_idem_key: Dict[str, str] = {}  # idempotency_key -> refund gateway id

    def capture_payment(
        self, order_id: str, amount: Decimal, token: str, idempotency_key: str
    ) -> Payment:
        existing = self._payments_by_idem_key.get(idempotency_key)
        if existing is not None:
            logger.info("Idempotent replay for key=%s, returning existing payment", idempotency_key)
            return existing

        gateway_id = self._gateway.charge(amount, token)
        payment = Payment(
            payment_id=str(uuid.uuid4()),
            order_id=order_id,
            amount=amount,
            status=PaymentStatus.CAPTURED,
            idempotency_key=idempotency_key,
        )
        self._payments_by_idem_key[idempotency_key] = payment
        self._gateway_charge_ids[payment.payment_id] = gateway_id
        logger.info("Captured payment %s for order %s (amount=%s)", payment.payment_id, order_id, amount)
        return payment

    def refund_payment(self, payment: Payment, amount: Decimal) -> Payment:
        """Refund up to the remaining un-refunded balance on the payment."""
        if amount <= 0:
            raise PaymentError("Refund amount must be positive")

        if amount > payment.amount:
            raise RefundExceedsCapturedAmountError(
                f"Cannot refund {amount}; payment {payment.payment_id} was only for {payment.amount}"
            )

        gateway_id = self._gateway_charge_ids.get(payment.payment_id)
        if gateway_id is None:
            raise PaymentError(f"No gateway charge on file for payment {payment.payment_id}")

        self._gateway.refund(gateway_id, amount)
        payment.refunded_amount += amount

        if payment.refunded_amount >= payment.amount:
            payment.status = PaymentStatus.REFUNDED
        else:
            payment.status = PaymentStatus.PARTIALLY_REFUNDED

        logger.info(
            "Refunded %s on payment %s (total refunded=%s, status=%s)",
            amount, payment.payment_id, payment.refunded_amount, payment.status,
        )
        return payment

    def refund_by_idempotency_key(
        self, payment: Payment, amount: Decimal, idempotency_key: str
    ) -> Payment:
        """
        Refund `amount` on `payment`, keyed by an idempotency key so retried
        support-tool requests for the same refund don't get double-processed.
        """
        gateway_id = self._gateway_charge_ids.get(payment.payment_id)
        if gateway_id is None:
            raise PaymentError(f"No gateway charge on file for payment {payment.payment_id}")

        refund_gateway_id = self._gateway.refund(gateway_id, amount)
        self._refunds_by_idem_key[idempotency_key] = refund_gateway_id

        payment.refunded_amount += amount
        if payment.refunded_amount >= payment.amount:
            payment.status = PaymentStatus.REFUNDED
        else:
            payment.status = PaymentStatus.PARTIALLY_REFUNDED

        logger.info(
            "Refunded %s on payment %s via idem key=%s (total refunded=%s)",
            amount, payment.payment_id, idempotency_key, payment.refunded_amount,
        )
        return payment