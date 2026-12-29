import XCTest
import FreeYogaDBPlusPlus
@testable import FreeYogaDBPlusPlusData

final class BundledDataTests: XCTestCase {
    func testBundledDatabaseLoadsAndValidates() throws {
        let db = try FreeYogaDBPlusPlusData.database()
        XCTAssertEqual(db.poses.count, 340)
        XCTAssertEqual(db.routines.count, 8)
        XCTAssertEqual(db.validate(), [])
    }

    func testBundledCopyMatchesGeneratedDatabase() throws {
        let root = URL(fileURLWithPath: #filePath)
            .deletingLastPathComponent().deletingLastPathComponent()
            .deletingLastPathComponent().deletingLastPathComponent()
            .deletingLastPathComponent().deletingLastPathComponent()
        let generated = root.appendingPathComponent("generated/free-yoga-db-plusplus.preview.json")
        XCTAssertEqual(try FreeYogaDBPlusPlusData.jsonData(), try Data(contentsOf: generated),
                       "run `make build` to refresh the bundled copy")
    }
}
