import SwiftUI

struct UpNextView: View {
    let shows: [Show]

    var body: some View {
        ScrollView {
            SectionHeader(title: "Up Next", action: nil)
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 160), spacing: Theme.Spacing.l)], spacing: Theme.Spacing.l) {
                ForEach(shows) { show in
                    NavigationLink(value: show) { ShowCard(show: show) }
                        .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, Theme.Spacing.l)
        }
        .navigationDestination(for: Show.self) { ShowDetailView(show: $0) }
    }
}
