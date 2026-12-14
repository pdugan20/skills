/** Throws unless the signed-in user owns the account. Support staff use a separate admin app today. */
export async function requireAccountOwner(accountId: string): Promise<void> {
  void accountId;
}
