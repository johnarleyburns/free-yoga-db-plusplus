import Foundation
import FreeYogaDBPlusPlus

/// The generated Free Yoga DB++ database (CC BY-SA 4.0), bundled so an app does
/// not have to ship or fetch the JSON itself. The code in `FreeYogaDBPlusPlus`
/// is MIT; this target carries the data and its licence.
public enum FreeYogaDBPlusPlusData {
    /// Location of the bundled database JSON.
    public static var jsonURL: URL {
        guard let url = Bundle.module.url(
            forResource: "free-yoga-db-plusplus.preview", withExtension: "json") else {
            preconditionFailure("free-yoga-db-plusplus.preview.json missing from bundle")
        }
        return url
    }

    /// Raw bytes of the bundled database, for callers with their own decoder.
    public static func jsonData() throws -> Data {
        try Data(contentsOf: jsonURL)
    }

    /// The bundled database, loaded with the package's own loader.
    public static func database() throws -> Database {
        try Database.load(from: jsonURL)
    }

    /// Credit line required by CC BY-SA 4.0 for the database content.
    public static let attribution =
        "Pose data from Open Yoga Poses (CC BY-SA 4.0), adapted by Free Yoga DB++ (CC BY-SA 4.0)."
}
