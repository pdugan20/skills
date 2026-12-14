import SwiftUI

struct MiniPlayerView: View {
    var body: some View {
        HStack(spacing: 12) {
            ArtworkView(size: 40)
            Text("Chapter 3").font(.subheadline)
            Spacer()
            Image(systemName: "play.fill")
        }
        .padding(10)
        .background(.regularMaterial, in: .rect(cornerRadius: 12))
    }
}
