import SwiftUI

/// Shared media card used by the home rails.
struct MediaCard<Artwork: View>: View {
    let title: String
    let subtitle: String?
    let artwork: Artwork
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            VStack(alignment: .leading, spacing: Theme.Spacing.xs) {
                artwork
                    .clipShape(RoundedRectangle(cornerRadius: Theme.Radius.card, style: .continuous))
                Text(title)
                    .font(.subheadline)
                    .foregroundStyle(Theme.Colors.primaryLabel)
                if let subtitle {
                    Text(subtitle)
                        .font(.caption)
                        .foregroundStyle(Theme.Colors.secondaryLabel)
                }
            }
        }
        .buttonStyle(.plain)
    }
}

#Preview("Media card") {
    MediaCard(title: "Night Shift", subtitle: "Season 2", artwork: Color.gray.frame(width: 160, height: 90), action: {})
}
