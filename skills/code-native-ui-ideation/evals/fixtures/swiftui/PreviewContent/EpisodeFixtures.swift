import Foundation

enum EpisodeFixtures {
    static let watched = Episode(id: 1, title: "Pilot", subtitle: "S1 E1", status: .watched)
    static let unwatched = Episode(id: 2, title: "The Crossing", subtitle: "S1 E2", status: .unwatched)
    static let inProgress = Episode(id: 3, title: "Low Tide", subtitle: "S1 E3", status: .inProgress(fraction: 0.4))
    static let airing = Episode(id: 4, title: "Landfall", subtitle: "S1 E4", status: .airing(date: Date(timeIntervalSince1970: 1_799_000_000)))
    static let longTitle = Episode(id: 5, title: "An Unusually Long Episode Title That Wraps Across Two Lines", subtitle: "S1 E5", status: .unwatched)

    static let all = [watched, unwatched, inProgress, airing, longTitle]
}
