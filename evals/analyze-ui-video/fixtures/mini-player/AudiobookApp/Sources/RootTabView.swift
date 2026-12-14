import SwiftUI

struct RootTabView: View {
    @State private var showingPlayer = false

    var body: some View {
        TabView {
            LibraryView().tabItem { Label("Library", systemImage: "books.vertical") }
            SearchView().tabItem { Label("Search", systemImage: "magnifyingglass") }
        }
        .safeAreaInset(edge: .bottom) {
            MiniPlayerView().onTapGesture { showingPlayer = true }
        }
        .fullScreenCover(isPresented: $showingPlayer) {
            PlayerView()
        }
    }
}
