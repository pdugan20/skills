import SwiftUI

struct Card: Identifiable {
    let id: Int
    let color: Color

    static let samples = [
        Card(id: 1, color: .blue), Card(id: 2, color: .orange),
        Card(id: 3, color: .purple), Card(id: 4, color: .green),
    ]
}

struct CardRow: View {
    @State private var cards = Card.samples

    var body: some View {
        ScrollView(.horizontal) {
            HStack(spacing: 15) {
                ForEach(cards) { card in
                    RoundedRectangle(cornerRadius: 14)
                        .fill(card.color)
                        .frame(width: 100, height: 120)
                        .transition(.asymmetric(insertion: .identity, removal: .opacity))
                        .onTapGesture { remove(card) }
                }
            }
            .padding(.horizontal, 20)
        }
    }

    private func remove(_ card: Card) {
        withAnimation(.easeInOut(duration: 0.5)) {
            cards.removeAll { $0.id == card.id }
        }
    }
}
