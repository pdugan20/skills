import SwiftUI

struct FeedCard: View {
    let item: FeedItem

    var body: some View {
        VStack(alignment: .leading) {
            if let data = item.heroImageData, let image = UIImage(data: data) {
                Image(uiImage: image).resizable().aspectRatio(16 / 9, contentMode: .fill)
            }
            Text(item.title).font(.headline)
        }
    }
}

struct FeedItem: Identifiable {
    let id: UUID
    let title: String
    let heroImageData: Data?
}
