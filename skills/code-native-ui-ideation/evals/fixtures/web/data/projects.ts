export type Project = { slug: string; title: string; summary: string; year: number; thumbnail: string; tags: string[] };

export const projects: Project[] = [
  { slug: 'tide-tables', title: 'Tide tables', summary: 'A coastal tide forecast built for glanceable reading.', year: 2026, thumbnail: '/thumbs/tide.jpg', tags: ['Data visualization'] },
  { slug: 'field-notes', title: 'Field notes', summary: 'An offline-first notebook for researchers in the field.', year: 2025, thumbnail: '/thumbs/notes.jpg', tags: ['Product design', 'iOS'] },
  { slug: 'transit-pulse', title: 'Transit pulse', summary: 'Live crowding for a city bus network.', year: 2025, thumbnail: '/thumbs/transit.jpg', tags: ['Data visualization', 'Web'] },
  { slug: 'a-very-long-project-title-about-civic-budget-explainers', title: 'A very long project title about civic budget explainers', summary: 'Interactive explainers for a city budget.', year: 2024, thumbnail: '/thumbs/budget.jpg', tags: ['Editorial'] },
];
