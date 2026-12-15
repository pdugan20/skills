from billing.charge import charge_order
from billing.store import store


def retry_unpaid_orders() -> None:
    for order in store.orders_with_status("pending"):
        charge_order(order.id)
