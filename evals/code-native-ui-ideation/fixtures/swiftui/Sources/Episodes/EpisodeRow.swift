import SwiftUI

struct EpisodeRow: View {
    let episode: Episode
    let toggle: () -> Void

    var body: some View {
        HStack(spacing: Theme.Spacing.m) {
            VStack(alignment: .leading, spacing: Theme.Spacing.xs) {
                Text(episode.title)
                    .font(Theme.Typography.rowTitle)
                Text(episode.subtitle)
                    .font(Theme.Typography.caption)
                    .foregroundStyle(Theme.Colors.secondaryLabel)
            }
            Spacer()
            EpisodeStatusControl(status: episode.status, toggle: toggle)
        }
    }
}
