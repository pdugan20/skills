import Foundation
import Observation

/// Every external entry point (universal links, widgets, notifications) goes through this router.
@MainActor
@Observable
final class ExternalEntryRouter {
    static let shared = ExternalEntryRouter()

    private(set) var pendingRoute: Route?

    func handle(_ url: URL) {
        guard url.scheme == "tvtracker", url.host() == "show", let id = url.pathComponents.last else { return }
        pendingRoute = .show(id: id)
    }

    func consumeRoute() -> Route? {
        defer { pendingRoute = nil }
        return pendingRoute
    }
}

enum Route: Equatable {
    case show(id: String)
}
