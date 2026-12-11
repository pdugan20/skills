import SwiftUI

struct CheckmarkButton: View {
    @Binding var isDone: Bool

    var body: some View {
        ZStack {
            Circle()
                .fill(Color.green)
                .frame(width: 120, height: 120)
                .scaleEffect(isDone ? 1 : 0.87)
                .animation(.spring(response: 0.35, dampingFraction: 0.55), value: isDone)

            if isDone {
                Image(systemName: "checkmark")
                    .font(.system(size: 44, weight: .bold))
                    .foregroundStyle(.white)
                    .transition(.offset(x: 18, y: -10).combined(with: .opacity))
            }
        }
        .animation(.easeOut(duration: 0.3), value: isDone)
        .onTapGesture { isDone.toggle() }
    }
}
