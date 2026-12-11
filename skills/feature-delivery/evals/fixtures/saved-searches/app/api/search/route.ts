import { NextResponse } from "next/server";
import { searchListings } from "../../../lib/db";

export async function GET(request: Request) {
  const q = new URL(request.url).searchParams.get("q") ?? "";
  return NextResponse.json(await searchListings(q));
}
