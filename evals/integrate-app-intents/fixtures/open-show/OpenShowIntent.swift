import AppIntents
import Foundation

struct OpenShowIntent: AppIntent {
    static let title: LocalizedStringResource = "Open Show"
    static let openAppWhenRun = true

    @Parameter(title: "Show")
    var show: ShowEntity

    @MainActor
    func perform() async throws -> some IntentResult {
        NotificationCenter.default.post(name: .openShow, object: show.id)
        return .result()
    }
}

extension Notification.Name {
    static let openShow = Notification.Name("openShow")
}
