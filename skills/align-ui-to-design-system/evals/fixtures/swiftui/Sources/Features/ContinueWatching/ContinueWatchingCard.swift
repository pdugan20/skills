import SwiftUI

/// Continue Watching card with the provider wordmark below it.
/// The artwork resumes playback and the caption opens details. Both actions are deliberate.
struct ContinueWatchingCard: View {
    let item: MediaItem
    let resume: () -> Void
    let showDetails: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            Button(action: resume) {
                Artwork(url: item.artworkURL)
                    .overlay(alignment: .bottom) {
                        ProgressView(value: item.progress)
                            .tint(.white)
                    }
                    .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Resume \(item.title)")

            Button(action: showDetails) {
                Text(item.title)
                    .font(.subheadline)
                    .foregroundStyle(Theme.Colors.primaryLabel)
                    .padding(.top, 6)
            }
            .buttonStyle(.plain)

            Image(item.providerWordmark)
                .resizable()
                .scaledToFit()
                .frame(height: 12)
                .foregroundStyle(Color(white: 0.55))
                .padding(.top, Theme.Spacing.xs)
                .accessibilityLabel(item.providerName)
        }
    }
}

#Preview("Continue Watching") {
    ContinueWatchingCard(item: .sample, resume: {}, showDetails: {})
        .frame(width: 180)
}
