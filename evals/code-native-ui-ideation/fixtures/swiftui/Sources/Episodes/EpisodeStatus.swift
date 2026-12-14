import Foundation

enum EpisodeStatus: Equatable {
    case unwatched
    case inProgress(fraction: Double)
    case watched
    case airing(date: Date)
}
