import AppIntents

struct AccountEntity: AppEntity {
    static let typeDisplayRepresentation: TypeDisplayRepresentation = "Account"
    static let defaultQuery = AccountQuery()
    let id: UUID
    let name: String
    let balance: Decimal
    let accountNumber: String

    var displayRepresentation: DisplayRepresentation {
        DisplayRepresentation(title: "\(name) \(accountNumber): \(balance)")
    }
}

struct ShowBalanceIntent: AppIntent {
    static let title: LocalizedStringResource = "Show Balance"

    @Parameter(title: "Account")
    var account: AccountEntity

    func perform() async throws -> some IntentResult & ProvidesDialog {
        .result(dialog: "\(account.name) has \(account.balance)")
    }
}
