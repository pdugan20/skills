import SwiftData
import SwiftUI

struct EpisodeRow: View {
    let episodeID: PersistentIdentifier
    @Query private var ratings: [Rating]
    @Query private var notes: [Note]
    @Environment(\.modelContext) private var context

    var body: some View {
        let episode = context.model(for: episodeID) as? Episode
        HStack {
            AsyncImage(url: episode?.stillURL) { $0.resizable() } placeholder: { Color.gray }
                .frame(width: 96, height: 54)
            VStack(alignment: .leading) {
                Text(episode?.title ?? "")
                Text(ratings.first { $0.episodeID == episode?.id }?.label ?? "Unrated")
                Text(notes.first { $0.episodeID == episode?.id }?.text ?? "")
            }
        }
    }
}
