import SwiftData
import SwiftUI

@main
struct TVTrackerApp: App {
    let container: ModelContainer
    let repository: LiveWatchRepository

    init() {
        container = try! ModelContainer(for: Episode.self)
        repository = LiveWatchRepository(modelContainer: container)
    }

    var body: some Scene {
        WindowGroup {
            HomeView(repository: repository)
        }
        .modelContainer(container)
    }
}
