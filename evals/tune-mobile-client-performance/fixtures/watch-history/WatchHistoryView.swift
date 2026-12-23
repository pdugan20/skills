import SwiftData
import SwiftUI

struct WatchHistoryView: View {
    @Query(sort: \Episode.watchedAt, order: .reverse) private var episodes: [Episode]

    var body: some View {
        List {
            ForEach(Array(episodes.enumerated()), id: \.offset) { _, episode in
                EpisodeRow(episodeID: episode.persistentModelID)
            }
        }
    }
}
