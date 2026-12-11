from server.app import mcp


@mcp.tool("billing")
def get_invoice(invoice_id: str) -> dict:
    """Fetch one invoice with its line items."""
