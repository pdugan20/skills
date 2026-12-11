import Foundation

/// The app locks after 5 minutes in the background and requires Face ID to unlock.
actor SessionStore {
    static let shared = SessionStore()
    private(set) var isUnlocked = false
}
