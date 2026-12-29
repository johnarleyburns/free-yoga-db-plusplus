import XCTest
@testable import FreeYogaDBPlusPlusMedia

final class YogaMediaTests: XCTestCase {
    func testEveryPoseHasAnApprovedRecordWithAttribution() {
        let records = YogaMedia.records()
        XCTAssertEqual(records.count, 340)
        XCTAssertEqual(Set(records.map(\.poseId)).count, 340)
        for r in records {
            XCTAssertFalse(r.attributionText.isEmpty, r.mediaId)
            XCTAssertFalse(r.license.isEmpty, r.mediaId)
            XCTAssertFalse(r.altText.isEmpty, r.mediaId)
        }
    }

    func testEveryRecordResolvesToABundledJPEG() throws {
        for r in YogaMedia.records() {
            let url = try XCTUnwrap(YogaMedia.url(forMediaFile: r.file), r.file)
            XCTAssertTrue(FileManager.default.fileExists(atPath: url.path), r.file)
        }
    }

    func testLookupByPoseAndUnknownInputs() {
        let first = YogaMedia.records()[0]
        XCTAssertNotNil(YogaMedia.url(forPoseId: first.poseId))
        XCTAssertNotNil(YogaMedia.attribution(forPoseId: first.poseId))
        XCTAssertNil(YogaMedia.url(forMediaFile: ""))
        XCTAssertNil(YogaMedia.url(forPoseId: "no-such-pose"))
        XCTAssertNil(YogaMedia.record(forPoseId: "no-such-pose"))
    }
}
