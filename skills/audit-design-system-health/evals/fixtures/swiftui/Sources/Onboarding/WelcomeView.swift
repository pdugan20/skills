import SwiftUI

struct WelcomeView: View {
    let start: () -> Void

    var body: some View {
        VStack(spacing: 24) {
            Text("Welcome")
                .font(.largeTitle)
            Button("Get started", action: start)
                .buttonStyle(.borderedProminent)
                .tint(Color(red: 0.18, green: 0.44, blue: 0.93))
        }
        .padding(24)
    }
}
