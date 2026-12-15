from dataclasses import dataclass

from billing.store import store


@dataclass
class RefundResult:
    ok: bool
    remaining_cents: int


def refund(order_id: str, amount_cents: int) -> RefundResult:
    order = store.get_order(order_id)
    available = order.total_cents - order.refunded_cents
    if amount_cents > available:
        return RefundResult(ok=False, remaining_cents=available)
    store.add_refund(order_id, amount_cents)
    return RefundResult(ok=True, remaining_cents=available - amount_cents)
