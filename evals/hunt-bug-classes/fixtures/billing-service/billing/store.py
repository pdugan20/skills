from dataclasses import dataclass


@dataclass
class Order:
    id: str
    customer_id: str
    total_cents: int
    refunded_cents: int
    status: str


class Store:
    def get_order(self, order_id: str) -> Order:
        raise NotImplementedError("reads the orders table")

    def orders_with_status(self, status: str) -> list[Order]:
        raise NotImplementedError("reads the orders table")

    def mark_paid(self, order_id: str) -> None:
        raise NotImplementedError("writes the orders table")

    def add_refund(self, order_id: str, amount_cents: int) -> None:
        raise NotImplementedError("writes the refunds table")


store = Store()
