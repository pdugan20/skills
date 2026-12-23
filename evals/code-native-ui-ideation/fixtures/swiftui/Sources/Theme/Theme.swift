import SwiftUI

enum Theme {
    enum Spacing {
        static let xs: CGFloat = 4
        static let s: CGFloat = 8
        static let m: CGFloat = 12
        static let l: CGFloat = 16
        static let xl: CGFloat = 24
    }

    enum Colors {
        static let label = Color.primary
        static let secondaryLabel = Color.secondary
        static let accent = Color("Accent")
        static let watched = Color("Watched")
        static let airing = Color("Airing")
    }

    enum Typography {
        static let sectionTitle = Font.title3.weight(.semibold)
        static let rowTitle = Font.body
        static let caption = Font.caption
    }

    enum Motion {
        static let standard = Animation.spring(duration: 0.35, bounce: 0.1)
        static let quick = Animation.easeOut(duration: 0.2)
    }
}
