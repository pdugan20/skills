import SwiftUI

struct PlayerView: View {
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        VStack(spacing: 24) {
            ArtworkView(size: 280)
            Text("Chapter 3 - The Long Road").font(.title3)
            ProgressView(value: 0.4)
        }
        .padding(32)
    }
}
