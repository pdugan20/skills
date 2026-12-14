import SwiftUI

struct FeaturedCard: View {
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
                        // Optical inset: the scrim's curve makes 10 read as the 12 grid.
                        .padding(.horizontal, 10)
                        .padding(.bottom, Theme.Spacing.s)
                }
        }
        .buttonStyle(.plain)
        .accessibilityElement(children: .combine)
    }
}
