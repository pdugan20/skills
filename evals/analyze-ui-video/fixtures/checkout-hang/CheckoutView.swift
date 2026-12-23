import SwiftUI

enum PaymentResult {
    case approved(receiptID: String)
    case declined(reason: String)
}

final class PaymentClient {
    func authorize(amount: Decimal, completion: @escaping (PaymentResult) -> Void) {
        // Calls back on a background queue with the processor's answer.
    }
}

@MainActor
final class CheckoutModel: ObservableObject {
    @Published var isPaying = false
    @Published var receiptID: String?
    @Published var errorMessage: String?
    private let client = PaymentClient()

    func pay(total: Decimal) async {
        isPaying = true
        let receipt: String? = await withCheckedContinuation { continuation in
            client.authorize(amount: total) { result in
                if case let .approved(receiptID) = result {
                    continuation.resume(returning: receiptID)
                }
            }
        }
        receiptID = receipt
        isPaying = false
    }
}

struct CheckoutView: View {
    @StateObject private var model = CheckoutModel()
    let total: Decimal = 129

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Checkout").font(.title2)
            Spacer()
            Button {
                Task { await model.pay(total: total) }
            } label: {
                if model.isPaying {
                    ProgressView().tint(.white)
                } else {
                    Text("Pay")
                }
            }
            .disabled(model.isPaying)
        }
        .padding(24)
    }
}
