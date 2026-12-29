import Foundation

/// One approved media record from `media/manifest.json`.
public struct YogaMediaRecord: Sendable, Codable, Hashable, Identifiable {
    public let mediaId: String
    public let poseId: String
    /// Path inside the bundle, for example `thumbs/wikimedia-cow.jpg`.
    public let file: String
    public let filePageUrl: String
    public let author: String
    public let license: String
    public let licenseUrl: String
    /// Ready-to-display credit including source link and changes made.
    public let attributionText: String
    public let altText: String
    /// True when the photo shows the closest cataloged base pose, not this pose.
    public let representative: Bool

    public var id: String { mediaId }

    private enum CodingKeys: String, CodingKey {
        case mediaId, poseId, file, filePageUrl, author, license, licenseUrl
        case attributionText, altText, representative
    }

    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        mediaId = try c.decode(String.self, forKey: .mediaId)
        poseId = try c.decode(String.self, forKey: .poseId)
        file = try c.decode(String.self, forKey: .file)
        filePageUrl = try c.decodeIfPresent(String.self, forKey: .filePageUrl) ?? ""
        author = try c.decodeIfPresent(String.self, forKey: .author) ?? ""
        license = try c.decodeIfPresent(String.self, forKey: .license) ?? ""
        licenseUrl = try c.decodeIfPresent(String.self, forKey: .licenseUrl) ?? ""
        attributionText = try c.decodeIfPresent(String.self, forKey: .attributionText) ?? ""
        altText = try c.decodeIfPresent(String.self, forKey: .altText) ?? ""
        representative = try c.decodeIfPresent(Bool.self, forKey: .representative) ?? false
    }
}

/// Bundled 800 px yoga pose photographs with per-file licence and credit.
/// Photos are CC BY / CC BY-SA / CC0 / public domain from Wikimedia Commons;
/// show `attribution(forPoseId:)` wherever a photo is shown, or list
/// `records()` on a credits screen. Photos of identifiable people have no
/// separate model release, so they are not cleared for marketing use.
public enum YogaMedia {
    private struct Manifest: Decodable { let media: [String: YogaMediaRecord] }

    private static let all: [YogaMediaRecord] = {
        guard let url = Bundle.module.url(forResource: "manifest", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let manifest = try? JSONDecoder().decode(Manifest.self, from: data) else { return [] }
        return manifest.media.values.sorted { $0.mediaId < $1.mediaId }
    }()

    private static let byPose: [String: YogaMediaRecord] =
        Dictionary(all.map { ($0.poseId, $0) }, uniquingKeysWith: { first, _ in first })

    /// Every approved record, sorted by `mediaId`.
    public static func records() -> [YogaMediaRecord] { all }

    public static func record(forPoseId poseId: String) -> YogaMediaRecord? { byPose[poseId] }

    /// File URL for a database `media.file` value such as `thumbs/wikimedia-cow.jpg`.
    public static func url(forMediaFile file: String) -> URL? {
        guard !file.isEmpty else { return nil }
        var name = file
        if name.hasPrefix("thumbs/") { name.removeFirst("thumbs/".count) }
        if name.hasSuffix(".jpg") { name.removeLast(".jpg".count) }
        return Bundle.module.url(forResource: name, withExtension: "jpg", subdirectory: "thumbs")
    }

    public static func url(forPoseId poseId: String) -> URL? {
        record(forPoseId: poseId).flatMap { url(forMediaFile: $0.file) }
    }

    public static func attribution(forPoseId poseId: String) -> String? {
        record(forPoseId: poseId)?.attributionText
    }
}
