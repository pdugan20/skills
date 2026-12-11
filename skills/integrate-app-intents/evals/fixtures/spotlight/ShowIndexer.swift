import CoreSpotlight
import Foundation

struct FollowedShow: Identifiable {
    let id: String
    let title: String
}

final class ShowIndexer {
    private let index = CSSearchableIndex.default()

    /// Called at launch and after every follow or unfollow.
    func rebuild(followed: [FollowedShow]) async throws {
        try await index.deleteAllSearchableItems()
        let items = followed.map { show in
            let attributes = CSSearchableItemAttributeSet(contentType: .content)
            attributes.title = show.title
            return CSSearchableItem(uniqueIdentifier: "show-\(show.id)", domainIdentifier: "followed-shows",
                                    attributeSet: attributes)
        }
        try await index.indexSearchableItems(items)
    }
}
