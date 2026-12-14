import type { Contact } from "./scoreHelper.ts";

/** How a contact's pigment lands: a dry brush skips over the paper's tooth, a wet one fills it. */
export function depositStyle(contact: Contact): { coverage: number; broken: boolean } {
  if (contact.dry === true) {
    return { coverage: 0.55 * contact.strength, broken: true };
  }
  return { coverage: contact.strength, broken: false };
}
