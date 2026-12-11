import SwiftUI

struct MiniPlayer: View {
    let isVisible: Bool

    var body: some View {
        if isVisible {
            PlayerBar()
                // Selected in design review: a short fade and slight scale, not the default slide.
                .transition(.opacity.combined(with: .scale(scale: 0.98)))
        }
    }
}
