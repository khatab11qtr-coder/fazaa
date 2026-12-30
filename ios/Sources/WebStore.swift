import CryptoKit
import Foundation

struct Manifest: Codable {
    var version: Int
    var minApp: Int
    var files: [String: String]
}

/// ملفات اللعبة: نسخة داخل التطبيق، ونسخة أحدث تنزل من GitHub إذا وجدت.
final class WebStore {
    static let remote = URL(string: "https://raw.githubusercontent.com/khatab11qtr-coder/fazaa/main/web/")!
    /// يزيد إذا صارت اللعبة تحتاج شي جديد من التطبيق نفسه.
    static let appLevel = 1

    let support: URL
    private let bundled = Bundle.main.resourceURL!.appendingPathComponent("web")
    private let defaults = UserDefaults.standard

    init() {
        support = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("fazaa")
        try? FileManager.default.createDirectory(at: support, withIntermediateDirectories: true)
    }

    private var downloaded: URL { support.appendingPathComponent("web") }

    private func manifest(in folder: URL) -> Manifest? {
        guard let data = try? Data(contentsOf: folder.appendingPathComponent("manifest.json")) else { return nil }
        return try? JSONDecoder().decode(Manifest.self, from: data)
    }

    var bundledVersion: Int { manifest(in: bundled)?.version ?? 0 }
    var downloadedVersion: Int { manifest(in: downloaded)?.version ?? 0 }
    private var badVersion: Int { defaults.integer(forKey: "badVersion") }

    /// ننسخ الملفات في الذاكرة مرة وحدة، عشان التحديث ما يخلط نسختين وأنت تلعب.
    func load() -> (version: Int, updated: Bool, files: [String: Data]) {
        let useNew = downloadedVersion > bundledVersion && downloadedVersion != badVersion
        let folder = useNew ? downloaded : bundled
        guard let list = manifest(in: folder) else { return (0, false, [:]) }
        var files: [String: Data] = [:]
        for name in list.files.keys { files[name] = try? Data(contentsOf: folder.appendingPathComponent(name)) }
        if useNew && files.count != list.files.count { markBad(list.version); return load() }
        return (list.version, useNew, files)
    }

    func markBad(_ version: Int) { defaults.set(version, forKey: "badVersion") }

    /// يرجع رقم النسخة الجديدة إذا نزلت كاملة وسليمة.
    func update(newerThan running: Int) async -> Int? {
        do {
            let data = try await fetch("manifest.json")
            let next = try JSONDecoder().decode(Manifest.self, from: data)
            guard next.version > running, next.version != badVersion, next.minApp <= Self.appLevel,
                  next.files["index.html"] != nil else { return nil }
            if next.version == downloadedVersion { return next.version }
            let temp = support.appendingPathComponent("next-\(UUID().uuidString)")
            defer { try? FileManager.default.removeItem(at: temp) }
            try FileManager.default.createDirectory(at: temp, withIntermediateDirectories: true)
            for (name, hash) in next.files {
                guard name == (name as NSString).lastPathComponent, !name.hasPrefix(".") else { return nil }
                // الملف اللي ما تغير ناخذه من الجهاز، وننزل الجديد بس
                var file = [downloaded, bundled].lazy
                    .compactMap { try? Data(contentsOf: $0.appendingPathComponent(name)) }
                    .first { self.digest($0) == hash }
                if file == nil { file = try await fetch(name) }
                guard let file, digest(file) == hash else { return nil }
                try file.write(to: temp.appendingPathComponent(name))
            }
            try data.write(to: temp.appendingPathComponent("manifest.json"))
            if FileManager.default.fileExists(atPath: downloaded.path) {
                _ = try FileManager.default.replaceItemAt(downloaded, withItemAt: temp)
            } else {
                try FileManager.default.moveItem(at: temp, to: downloaded)
            }
            return next.version
        } catch {
            return nil
        }
    }

    private func digest(_ data: Data) -> String {
        SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    }

    private func fetch(_ name: String) async throws -> Data {
        var request = URLRequest(url: Self.remote.appendingPathComponent(name))
        request.cachePolicy = .reloadIgnoringLocalCacheData
        request.timeoutInterval = 30
        let (data, response) = try await URLSession.shared.data(for: request)
        guard (response as? HTTPURLResponse)?.statusCode == 200 else { throw URLError(.badServerResponse) }
        return data
    }
}
