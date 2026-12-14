import SwiftUI

struct SettingsView: View {
    var body: some View {
        List {
            Section {
                PlaybackQualityPicker()
            }
            Section {
                Text("Signed in as Sam")
                    .foregroundStyle(Color(red: 0.4, green: 0.4, blue: 0.42))
                    .padding(16)
            }
        }
    }
}
