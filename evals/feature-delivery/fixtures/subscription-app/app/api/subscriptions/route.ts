import { NextResponse } from "next/server";
import { requireAccountOwner } from "../../../lib/auth";
import { db } from "../../../lib/db";

export async function GET(request: Request) {
  const id = new URL(request.url).searchParams.get("id") ?? "";
  const subscription = await db.subscriptions.find(id);
  await requireAccountOwner(subscription.account_id);
  return NextResponse.json(subscription);
}
