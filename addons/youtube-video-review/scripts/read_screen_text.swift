// Read text from a small set of locally decoded frames with macOS Vision.
import Foundation
import Vision

struct Line: Encodable {
    let text: String
    let confidence: Float
}

struct Frame: Encodable {
    let file: String
    let lines: [Line]
}

let paths = Array(CommandLine.arguments.dropFirst())
guard (1...12).contains(paths.count) else {
    FileHandle.standardError.write(Data("Usage: swift read_screen_text.swift FRAME.png [FRAME.png ...] (up to 12)\n".utf8))
    exit(2)
}

do {
    var results: [Frame] = []
    for path in paths {
        let url = URL(fileURLWithPath: path)
        let info = try url.resourceValues(forKeys: [.isRegularFileKey])
        guard info.isRegularFile == true, ["png", "jpg", "jpeg"].contains(url.pathExtension.lowercased()) else {
            throw NSError(domain: "FrameReader", code: 1, userInfo: [NSLocalizedDescriptionKey: "Expected a local PNG or JPEG: \(path)"])
        }
        let request = VNRecognizeTextRequest()
        request.recognitionLevel = .accurate
        request.usesLanguageCorrection = false
        try VNImageRequestHandler(url: url).perform([request])
        let lines = (request.results ?? []).compactMap { observation -> Line? in
            guard let match = observation.topCandidates(1).first else { return nil }
            return Line(text: match.string, confidence: match.confidence)
        }
        results.append(Frame(file: url.lastPathComponent, lines: lines))
    }
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
    FileHandle.standardOutput.write(try encoder.encode(results))
    print()
} catch {
    FileHandle.standardError.write(Data("\(error.localizedDescription)\n".utf8))
    exit(1)
}
