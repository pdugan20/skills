import Foundation
import SwiftData

@Model final class Episode {
    var id: String
    var title: String
    var stillURL: URL?
    var watchedAt: Date
    init(id: String, title: String, stillURL: URL?, watchedAt: Date) {
        self.id = id; self.title = title; self.stillURL = stillURL; self.watchedAt = watchedAt
    }
}

@Model final class Rating {
    var episodeID: String
    var label: String
    init(episodeID: String, label: String) { self.episodeID = episodeID; self.label = label }
}

@Model final class Note {
    var episodeID: String
    var text: String
    init(episodeID: String, text: String) { self.episodeID = episodeID; self.text = text }
}
