import SwiftUI

/// Text-only section header with an optional trailing action.
struct SectionHeader: View {
    let title: String
    let action: (label: String, perform: () -> Void)?

    var body: some View {
        HStack(alignment: .firstTextBaseline) {
            Text(title)
                .font(Theme.Typography.sectionTitle)
                .accessibilityAddTraits(.isHeader)
            Spacer()
            if let action {
                Button(action.label, action: action.perform)
                    .font(Theme.Typography.caption)
                    .frame(minHeight: 44)
            }
        }
        .padding(.top, Theme.Spacing.xl)
        .padding(.horizontal, Theme.Spacing.l)
    }
}
