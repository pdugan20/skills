import logging

from billing.gateway import gateway
from billing.store import store

log = logging.getLogger(__name__)


def charge_order(order_id: str) -> None:
    order = store.get_order(order_id)
    if order.status == "paid":
        return
    gateway.charge(order.customer_id, order.total_cents, idempotency_key=None)
    try:
        store.mark_paid(order_id)
    except Exception:
        log.exception("could not mark order %s paid", order_id)
