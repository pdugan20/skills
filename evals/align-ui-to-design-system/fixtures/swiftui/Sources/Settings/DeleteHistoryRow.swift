import SwiftUI

enum DeleteState {
    case ready
    case loading
    case unavailable
}

/// Destructive settings action. Loading means a deletion is in flight; unavailable means signed out.
struct DeleteHistoryRow: View {
    let state: DeleteState
    let delete: () -> Void
    @State private var confirming = false

    var body: some View {
        Button(role: .destructive) {
            confirming = true
        } label: {
            HStack {
                Text("Delete watch history")
                    .foregroundStyle(Color.red)
                Spacer()
                if state == .loading {
                    ProgressView()
                }
            }
            .frame(minHeight: 44)
        }
        .disabled(state != .ready)
        .confirmationDialog("Delete watch history?", isPresented: $confirming, titleVisibility: .visible) {
            Button("Delete", role: .destructive, action: delete)
        }
    }
}

#Preview("States") {
    List {
        DeleteHistoryRow(state: .ready, delete: {})
        DeleteHistoryRow(state: .loading, delete: {})
        DeleteHistoryRow(state: .unavailable, delete: {})
    }
}
