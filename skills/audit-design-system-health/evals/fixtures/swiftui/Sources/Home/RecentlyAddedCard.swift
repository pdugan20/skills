import SwiftUI

struct RecentlyAddedCard: View {
    let item: MediaItem
    let open: () -> Void

    var body: some View {
        Button(action: open) {
            Artwork(url: item.artworkURL)
                .overlay(alignment: .bottomLeading) {
                    LinearGradient(colors: [.clear, .black.opacity(0.6)], startPoint: .center, endPoint: .bottom)
                    Text(item.title)
                        .font(.headline)
                        .foregroundStyle(.white)
                        .padding(.horizontal, 10)
                        .padding(.bottom, Theme.Spacing.s)
                }
        }
        .buttonStyle(.plain)
    }
}
