import XCTest
@testable import FreeYogaDBPlusPlusMedia

final class YogaMediaTests: XCTestCase {
    func testEveryPoseHasAnApprovedRecordWithAttribution() {
        let records = YogaMedia.records()
        XCTAssertEqual(records.count, 354)
        XCTAssertEqual(Set(records.filter { $0.routineId == nil }.map(\.poseId)).count, 340)
        XCTAssertEqual(Set(records.compactMap(\.routineId)).count, 8)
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

    func testRoutineCoversAndPrimaryPosePhotos() throws {
        let cover = try XCTUnwrap(YogaMedia.record(forRoutineId: "sunrise-salute"))
        XCTAssertEqual(cover.mediaId, "routine-sunrise-salute")
        XCTAssertNotNil(YogaMedia.url(forMediaFile: cover.file))
        XCTAssertNil(YogaMedia.record(forRoutineId: "no-such-routine"))
        XCTAssertNil(YogaMedia.record(forPoseId: ""))
        // Two photos exist; the one marked primary wins over ID order.
        XCTAssertEqual(YogaMedia.record(forPoseId: "half-tortoise")?.mediaId, "half-tortoise-hot26")
        XCTAssertEqual(YogaMedia.record(forPoseId: "locust-i")?.mediaId, "locust-i-hot26")
    }

    func testLookupByPoseAndUnknownInputs() throws {
        let first = try XCTUnwrap(YogaMedia.records().first { $0.routineId == nil })
        XCTAssertNotNil(YogaMedia.url(forPoseId: first.poseId))
        XCTAssertNotNil(YogaMedia.attribution(forPoseId: first.poseId))
        XCTAssertNil(YogaMedia.url(forMediaFile: ""))
        XCTAssertNil(YogaMedia.url(forPoseId: "no-such-pose"))
        XCTAssertNil(YogaMedia.record(forPoseId: "no-such-pose"))
    }
}
