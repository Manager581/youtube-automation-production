// ear WINDOW HOP FILE... : what the Mac's own sound recogniser hears, window by window. One JSON line per file.
import Foundation
import SoundAnalysis
import AVFoundation
import CoreMedia
final class Obs: NSObject, SNResultsObserving {
    var rows: [[String: Any]] = []
    func request(_ r: SNRequest, didProduce result: SNResult) {
        guard let c = result as? SNClassificationResult else { return }
        let top = c.classifications.prefix(80).filter { $0.confidence > 0.01 }.map { [$0.identifier, (Double($0.confidence) * 1000).rounded() / 1000] as [Any] }
        rows.append(["t": (c.timeRange.start.seconds * 1000).rounded() / 1000, "d": (c.timeRange.duration.seconds * 1000).rounded() / 1000, "top": top])
    }
    func request(_ r: SNRequest, didFailWithError e: Error) { FileHandle.standardError.write("fail \(e)\n".data(using: .utf8)!) }
}
let a = CommandLine.arguments
if a.count == 2 && a[1] == "list" { let r = try SNClassifySoundRequest(classifierIdentifier: .version1); print(r.knownClassifications.joined(separator: " ")); print(r.windowDurationConstraint); exit(0) }
let win = Double(a[1])!, hop = Double(a[2])!
for p in a[3...] {
    do {
        let an = try SNAudioFileAnalyzer(url: URL(fileURLWithPath: p)); let r = try SNClassifySoundRequest(classifierIdentifier: .version1)
        r.windowDuration = CMTime(seconds: win, preferredTimescale: 48000); r.overlapFactor = max(0, min(0.99, 1 - hop / win)); let o = Obs(); try an.add(r, withObserver: o); an.analyze()
        let d = try JSONSerialization.data(withJSONObject: ["file": p, "rows": o.rows]); print(String(data: d, encoding: .utf8)!)
    } catch { print("{\"file\": \"\(p)\", \"error\": \"\(error)\"}") }
}
