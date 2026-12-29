// swift-tools-version: 6.0
import PackageDescription

// Root manifest so the repository is consumable by SwiftPM URL dependencies and
// Xcode. Three products keep the licence split explicit:
//   FreeYogaDBPlusPlus       MIT code: loader, search, routine expansion
//   FreeYogaDBPlusPlusData   CC BY-SA 4.0 database JSON, bundled
//   FreeYogaDBPlusPlusMedia  approved Wikimedia Commons thumbnails, each with
//                            its own licence and attribution in manifest.json
// Link only what you need; the media target adds about 21 MB.
let package = Package(
    name: "FreeYogaDBPlusPlus",
    platforms: [.iOS(.v15), .macOS(.v12), .watchOS(.v8)],
    products: [
        .library(name: "FreeYogaDBPlusPlus", targets: ["FreeYogaDBPlusPlus"]),
        .library(name: "FreeYogaDBPlusPlusData", targets: ["FreeYogaDBPlusPlusData"]),
        .library(name: "FreeYogaDBPlusPlusMedia", targets: ["FreeYogaDBPlusPlusMedia"]),
    ],
    targets: [
        .target(
            name: "FreeYogaDBPlusPlus",
            path: "packages/swift/FreeYogaDBPlusPlus/Sources/FreeYogaDBPlusPlus"
        ),
        .target(
            name: "FreeYogaDBPlusPlusData",
            dependencies: ["FreeYogaDBPlusPlus"],
            path: "packages/swift/FreeYogaDBPlusPlus/Sources/FreeYogaDBPlusPlusData",
            resources: [.copy("Resources/free-yoga-db-plusplus.preview.json")]
        ),
        .target(
            name: "FreeYogaDBPlusPlusMedia",
            path: "media",
            exclude: ["README.md", "candidates.json"],
            sources: ["Swift"],
            resources: [.copy("thumbs"), .copy("manifest.json")]
        ),
        .testTarget(
            name: "FreeYogaDBPlusPlusTests",
            dependencies: ["FreeYogaDBPlusPlus"],
            path: "packages/swift/FreeYogaDBPlusPlus/Tests/FreeYogaDBPlusPlusTests"
        ),
        .testTarget(
            name: "FreeYogaDBPlusPlusDataTests",
            dependencies: ["FreeYogaDBPlusPlus", "FreeYogaDBPlusPlusData"],
            path: "packages/swift/FreeYogaDBPlusPlus/Tests/FreeYogaDBPlusPlusDataTests"
        ),
        .testTarget(
            name: "FreeYogaDBPlusPlusMediaTests",
            dependencies: ["FreeYogaDBPlusPlusMedia"],
            path: "packages/swift/FreeYogaDBPlusPlus/Tests/FreeYogaDBPlusPlusMediaTests"
        ),
    ],
    swiftLanguageModes: [.v5]
)
