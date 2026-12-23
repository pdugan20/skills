import SwiftUI

/// Toggles an episode between watched and unwatched. Airing episodes can't be marked yet.
struct EpisodeStatusControl: View {
    let status: EpisodeStatus
    let toggle: () -> Void

    var body: some View {
        Button(action: toggle) {
            Image(systemName: symbol)
                .foregroundStyle(status == .watched ? Theme.Colors.watched : Theme.Colors.secondaryLabel)
                .frame(minWidth: 44, minHeight: 44)
        }
        .disabled(isAiring)
        .accessibilityLabel(label)
    }

    private var isAiring: Bool {
        if case .airing = status { return true }
        return false
    }

    private var symbol: String {
        switch status {
        case .watched: "checkmark.circle.fill"
        case .inProgress: "circle.lefthalf.filled"
        case .unwatched: "circle"
        case .airing: "clock"
        }
    }

    private var label: String {
        switch status {
        case .watched: "Watched"
        case .inProgress: "In progress"
        case .unwatched: "Not watched"
        case .airing: "Not aired yet"
        }
    }
}
