import Foundation
import SwiftData

enum WatchError: Error, Equatable {
    case signedOut
    case episodeNotFound
}

protocol WatchRepository: Sendable {
    /// Marks the episode watched locally, then syncs it to Firestore. Validates the session first.
    func markWatched(episodeID: UUID) async throws
}

/// The only path for watch mutations. It owns validation, the SwiftData write and the Firestore sync.
@ModelActor
actor LiveWatchRepository: WatchRepository {
    private var session: SessionStore { SessionStore.shared }

    func markWatched(episodeID: UUID) async throws {
        guard await session.isSignedIn else { throw WatchError.signedOut }
        let descriptor = FetchDescriptor<Episode>(predicate: #Predicate { $0.id == episodeID })
        guard let episode = try modelContext.fetch(descriptor).first else { throw WatchError.episodeNotFound }
        episode.watchedAt = .now
        try modelContext.save()
        try await FirestoreSync.shared.recordWatched(episodeID: episodeID)
    }
}
