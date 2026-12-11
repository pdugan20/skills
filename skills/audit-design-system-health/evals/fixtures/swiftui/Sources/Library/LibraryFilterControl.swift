import SwiftUI

/// Hand-built segmented control for library filters.
struct LibraryFilterControl: View {
    @Binding var filter: LibraryFilter

    var body: some View {
        HStack(spacing: 0) {
            ForEach(LibraryFilter.allCases, id: \.self) { option in
                Button(option.title) { filter = option }
                    .padding(.vertical, 6)
                    .frame(maxWidth: .infinity)
                    .background(filter == option ? Theme.Colors.accent : .clear)
            }
        }
        .frame(minHeight: 44)
    }
}
