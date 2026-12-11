import SwiftUI

struct RecentlyAddedCard: View {
    let item: MediaItem
    let open: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.xs) {
            MediaCard(title: item.title, subtitle: nil, artwork: Artwork(url: item.artworkURL), action: open)
            // Provider wordmark, drawn here because there's no shared wordmark view yet.
            Image(item.providerWordmark)
                .resizable()
                .scaledToFit()
                .frame(height: 12)
                .foregroundStyle(Theme.Colors.secondaryLabel)
                .accessibilityLabel(item.providerName)
        }
    }
}
