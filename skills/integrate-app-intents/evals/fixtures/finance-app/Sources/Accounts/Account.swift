import Foundation

/// A bank account the user linked. Balances and account numbers are private.
struct Account: Identifiable, Sendable {
    let id: UUID
    let nickname: String
    let lastFour: String
    let balance: Decimal
}
