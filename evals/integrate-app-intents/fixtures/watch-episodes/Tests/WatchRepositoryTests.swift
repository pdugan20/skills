import Foundation
import Testing
@testable import TVTracker

@Suite struct WatchRepositoryTests {
    @Test func signedOutUsersCannotMarkWatched() async throws {
        let repository = try LiveWatchRepository.inMemory(signedIn: false)
        await #expect(throws: WatchError.signedOut) { try await repository.markWatched(episodeID: UUID()) }
    }
}
