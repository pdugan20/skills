#if DEBUG
import SwiftUI

/// Component-review surface, compiled into debug builds only.
struct PreviewCatalogView: View {
    var body: some View {
        List {
            Section("Episode status") {
                ForEach(EpisodeFixtures.all) { episode in
                    EpisodeRow(episode: episode, toggle: {})
                }
            }
            Section("Section header") {
                SectionHeader(title: "Continue Watching", action: ("See all", {}))
                SectionHeader(title: EpisodeFixtures.longTitle.title, action: nil)
            }
        }
    }
}
#endif
