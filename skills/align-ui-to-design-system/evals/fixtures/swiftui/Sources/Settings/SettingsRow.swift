import SwiftUI

/// Navigation row used by most of Settings.
struct SettingsRow: View {
    let title: String
    let open: () -> Void
    @ScaledMetric(relativeTo: .body) private var minHeight = Theme.Row.minHeight

    var body: some View {
        Button(action: open) {
            HStack {
                Text(title)
                    .foregroundStyle(Theme.Colors.primaryLabel)
                Spacer()
                Image(systemName: "chevron.right")
                    .foregroundStyle(Theme.Colors.secondaryLabel)
            }
            .frame(minHeight: minHeight)
        }
    }
}
