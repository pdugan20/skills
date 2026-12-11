import Foundation

/// Reads accounts for the signed-in user. Throws when the session is locked or signed out.
actor AccountStore {
    static let shared = AccountStore()

    func accounts() async throws -> [Account] {
        guard await SessionStore.shared.isUnlocked else { throw AccountError.locked }
        return []
    }
}

enum AccountError: Error {
    case locked
}
