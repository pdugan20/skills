import SwiftUI

struct ContinueWatchingCard: View {
    let item: MediaItem
    let resume: () -> Void
    let remove: () -> Void

    var body: some View {
        Button(action: resume) {
            Artwork(url: item.artworkURL)
                .overlay(alignment: .bottomLeading) {
                    LinearGradient(colors: [.clear, .black.opacity(0.6)], startPoint: .center, endPoint: .bottom)
                    VStack(alignment: .leading, spacing: Theme.Spacing.xs) {
                        Text(item.title)
                            .font(.headline)
                            .foregroundStyle(.white)
                        ProgressView(value: item.progress)
                            .tint(.white)
                    }
                    .padding(.horizontal, 10)
                    .padding(.bottom, Theme.Spacing.s)
                }
        }
        .buttonStyle(.plain)
        .contextMenu {
            Button("Remove from Continue Watching", role: .destructive, action: remove)
        }
    }
}
