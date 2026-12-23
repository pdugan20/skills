class Gateway:
    def charge(self, customer_id: str, amount_cents: int, idempotency_key: str | None) -> str:
        raise NotImplementedError("calls the payment provider")


gateway = Gateway()
