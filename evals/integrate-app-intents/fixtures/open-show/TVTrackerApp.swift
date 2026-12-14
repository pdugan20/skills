import SwiftUI

@main
struct TVTrackerApp: App {
    @State private var path: [Route] = []
    private let router = ExternalEntryRouter.shared

    var body: some Scene {
        WindowGroup {
            NavigationStack(path: $path) {
                HomeView()
                    .navigationDestination(for: Route.self) { route in
                        if case let .show(id) = route { ShowDetailView(showID: id) }
                    }
            }
            .onOpenURL { router.handle($0) }
            .onChange(of: router.pendingRoute) { _, _ in
                if let route = router.consumeRoute() { path.append(route) }
            }
            .onReceive(NotificationCenter.default.publisher(for: .openShow)) { note in
                if let id = note.object as? String { path.append(.show(id: id)) }
            }
        }
    }
}
