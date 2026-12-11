import { NextResponse } from "next/server";
import { verifySignature } from "../../../../lib/billing";
import { db } from "../../../../lib/db";

/** Applies provider subscription.updated events. Other events are ignored today. */
export async function POST(request: Request) {
  const event = await verifySignature(request);
  if (event.type === "subscription.updated") {
    await db.subscriptions.updateByProviderId(event.data.id, { status: event.data.status });
  }
  return NextResponse.json({ received: true });
}
