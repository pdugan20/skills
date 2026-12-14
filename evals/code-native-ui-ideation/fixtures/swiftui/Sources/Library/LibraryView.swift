import SwiftUI

struct LibraryView: View {
    let continueWatching: [Show]
    let favorites: [Show]
    let seeAll: () -> Void

    var body: some View {
        List {
            Section {
                ForEach(continueWatching) { ShowCard(show: $0) }
            } header: {
                SectionHeader(title: "Continue Watching", action: ("See all", seeAll))
            }
            Section {
                ForEach(favorites) { ShowCard(show: $0) }
            } header: {
                SectionHeader(title: "Favorites", action: nil)
            }
        }
    }
}
