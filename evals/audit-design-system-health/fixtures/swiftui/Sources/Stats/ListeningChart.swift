import Charts
import SwiftUI

/// Genre colors are a data palette, fixed so a genre keeps its color across years.
enum GenreColors {
    static let drama = Color(red: 0.31, green: 0.47, blue: 0.65)
    static let comedy = Color(red: 0.95, green: 0.56, blue: 0.17)
    static let documentary = Color(red: 0.35, green: 0.63, blue: 0.31)
}

struct ListeningChart: View {
    let minutes: [GenreMinutes]

    var body: some View {
        Chart(minutes) { entry in
            BarMark(x: .value("Genre", entry.genre), y: .value("Minutes", entry.minutes))
                .foregroundStyle(by: .value("Genre", entry.genre))
        }
        .chartForegroundStyleScale(["Drama": GenreColors.drama, "Comedy": GenreColors.comedy, "Documentary": GenreColors.documentary])
    }
}
