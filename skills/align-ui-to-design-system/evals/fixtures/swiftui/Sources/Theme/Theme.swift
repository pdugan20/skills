import SwiftUI

/// Central design values. Components use these instead of literals.
enum Theme {
    enum Spacing {
        static let xs: CGFloat = 4
        static let s: CGFloat = 8
        static let m: CGFloat = 12
        static let l: CGFloat = 16
    }

    enum Radius {
        static let card: CGFloat = 16
        static let control: CGFloat = 8
    }

    enum Colors {
        static let primaryLabel = Color.primary
        static let secondaryLabel = Color.secondary
        /// Semantic destructive tint from the asset catalog. Adapts to appearance and contrast settings.
        static let destructive = Color("Destructive")
    }

    enum Row {
        /// Base minimum height for settings rows. Scale it with @ScaledMetric.
        static let minHeight: CGFloat = 44
    }
}
