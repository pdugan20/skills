# Billing provider notes

- Subscriptions support pause_collection with behavior "void" (no invoices while paused) and an optional resumes_at.
- Every mutating request accepts an Idempotency-Key header, kept for 24 hours.
- The provider sends subscription.updated and subscription.paused / subscription.resumed webhooks, at least once and possibly out of order.
- The provider has a sandbox with test clocks for simulating renewals.
