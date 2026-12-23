import SwiftUI

struct PlaybackQualityPicker: View {
    @AppStorage("quality") private var quality = "Auto"

    var body: some View {
        Picker("Quality", selection: $quality) {
            ForEach(["Auto", "High", "Data Saver"], id: \.self) { Text($0) }
        }
        .pickerStyle(.segmented)
    }
}
