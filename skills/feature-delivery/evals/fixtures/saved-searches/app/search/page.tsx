import { searchListings } from "../../lib/db";

export default async function SearchPage({ searchParams }: { searchParams: Promise<{ q?: string }> }) {
  const { q = "" } = await searchParams;
  const results = q ? await searchListings(q) : [];
  return (
    <main>
      <form>
        <input name="q" defaultValue={q} aria-label="Search listings" />
      </form>
      <ul>
        {results.map((listing) => (
          <li key={listing.id}>{listing.title}</li>
        ))}
      </ul>
    </main>
  );
}
