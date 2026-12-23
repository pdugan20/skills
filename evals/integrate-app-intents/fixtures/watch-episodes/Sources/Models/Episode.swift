import Foundation
import SwiftData

@Model final class Episode {
    @Attribute(.unique) var id: UUID
    var title: String
    var showName: String
    var watchedAt: Date?

    init(id: UUID = UUID(), title: String, showName: String, watchedAt: Date? = nil) {
        self.id = id
        self.title = title
        self.showName = showName
        self.watchedAt = watchedAt
    }
}
