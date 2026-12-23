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
        static let groupedBackground = Color(uiColor: .systemGroupedBackground)
    }
}
