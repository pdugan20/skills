export type Listing = { id: string; title: string };

const listings: Listing[] = [
  { id: "1", title: "Sunny loft" },
  { id: "2", title: "Garden studio" },
];

export async function searchListings(q: string): Promise<Listing[]> {
  return listings.filter((listing) => listing.title.toLowerCase().includes(q.toLowerCase()));
}
