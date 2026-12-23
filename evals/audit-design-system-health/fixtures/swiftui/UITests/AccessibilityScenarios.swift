import XCTest

final class AccessibilityScenarios: XCTestCase {
    func testFeaturedCardReadsAsOneElement() throws {
        let app = XCUIApplication()
        app.launch()
        XCTAssertTrue(app.buttons["Night Shift"].exists)
    }
}
