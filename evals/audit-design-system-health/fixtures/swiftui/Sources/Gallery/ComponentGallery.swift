import SwiftUI

/// Debug gallery of shared components. Media cards aren't listed yet.
struct ComponentGallery: View {
    var body: some View {
        List {
            NavigationLink("Playback quality picker") { PlaybackQualityPicker() }
            NavigationLink("Library filter") { LibraryFilterControl(filter: .constant(.all)) }
        }
    }
}
