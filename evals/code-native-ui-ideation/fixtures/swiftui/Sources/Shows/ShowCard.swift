import SwiftUI

/// Show card in the Up Next grid. Tapping opens ShowDetailView with a standard push today.
struct ShowCard: View {
    let show: Show

    var body: some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.s) {
            Artwork(url: show.artworkURL)
                .aspectRatio(16 / 9, contentMode: .fill)
                .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
            Text(show.title)
                .font(Theme.Typography.rowTitle)
            Text(show.nextEpisode)
                .font(Theme.Typography.caption)
                .foregroundStyle(Theme.Colors.secondaryLabel)
        }
    }
}
