import UIKit
import WebKit

final class GameViewController: UIViewController, WKScriptMessageHandler, WKNavigationDelegate, WKURLSchemeHandler {
    private let store = WebStore()
    private var webView: WKWebView!
    private var files: [String: Data] = [:]
    private var version = 0
    private var usingUpdate = false
    private var ready = false
    private var checking = false
    private var waiting: Int?
    private var saved: [String: String] = [:]
    private var saveTask: Task<Void, Never>?

    private var savedURL: URL { store.support.appendingPathComponent("saved.json") }

    override var prefersStatusBarHidden: Bool { true }
    override var prefersHomeIndicatorAutoHidden: Bool { true }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(named: "Maroon")
        if let data = try? Data(contentsOf: savedURL) {
            saved = (try? JSONDecoder().decode([String: String].self, from: data)) ?? [:]
        }
        let config = WKWebViewConfiguration()
        config.setURLSchemeHandler(self, forURLScheme: "fazaa")
        config.mediaTypesRequiringUserActionForPlayback = []
        config.allowsInlineMediaPlayback = true
        config.userContentController.add(self, name: "fazaa")
        config.userContentController.addUserScript(
            WKUserScript(source: keeper(), injectionTime: .atDocumentStart, forMainFrameOnly: true))
        webView = WKWebView(frame: .zero, configuration: config)
        webView.navigationDelegate = self
        webView.isOpaque = false
        webView.backgroundColor = .clear
        webView.scrollView.contentInsetAdjustmentBehavior = .never
        webView.allowsLinkPreview = false
        webView.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(webView)
        let safe = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([
            webView.topAnchor.constraint(equalTo: safe.topAnchor),
            webView.bottomAnchor.constraint(equalTo: view.bottomAnchor),
            webView.leadingAnchor.constraint(equalTo: safe.leadingAnchor),
            webView.trailingAnchor.constraint(equalTo: safe.trailingAnchor),
        ])
        start()
    }

    /// نسخة ثانية من بيانات اللعبة عند التطبيق نفسه، ترجع إذا iPadOS نظف تخزين الويب.
    private func keeper() -> String {
        let json = (try? JSONEncoder().encode(saved)).flatMap { String(data: $0, encoding: .utf8) } ?? "{}"
        return """
        window.fazaaApp=2;(()=>{const s=\(json);try{for(const k in s)if(localStorage.getItem(k)===null)localStorage.setItem(k,s[k])}catch{}
        const set=Storage.prototype.setItem;
        Storage.prototype.setItem=function(k,v){set.call(this,k,v);
        if(String(k).startsWith('fazaa-'))webkit.messageHandlers.fazaa.postMessage({save:[String(k),String(v)]})}})()
        """
    }

    private func start() {
        (version, usingUpdate, files) = store.load()
        ready = false
        webView.load(URLRequest(url: URL(string: "fazaa://app/index.html")!))
        guard usingUpdate else { return }
        // إذا النسخة المحدثة ما اشتغلت، نرجع للنسخة اللي داخل التطبيق
        let trying = version
        DispatchQueue.main.asyncAfter(deadline: .now() + 12) { [weak self] in
            guard let self, self.version == trying, self.usingUpdate, !self.ready,
                  UIApplication.shared.applicationState == .active else { return }
            self.store.markBad(trying)
            self.start()
        }
    }

    func checkForUpdate() {
        guard !checking else { return }
        checking = true
        Task { @MainActor in
            defer { checking = false }
            if let next = await store.update(newerThan: version) {
                waiting = next
                announce()
            }
            report()
        }
    }

    private func announce() {
        guard ready, let waiting, waiting > version else { return }
        webView.evaluateJavaScript("window.fazaaUpdate?.()")
    }

    private func report() {
        let status: [String: Any] = ["running": version, "bundled": store.bundledVersion,
                                     "downloaded": store.downloadedVersion, "ready": ready]
        if let data = try? JSONSerialization.data(withJSONObject: status) {
            try? data.write(to: store.support.appendingPathComponent("status.json"))
        }
    }

    // MARK: رسائل اللعبة

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any] else { return }
        if let pair = body["save"] as? [String], pair.count == 2 {
            saved[pair[0]] = pair[1]
            saveTask?.cancel()
            saveTask = Task { @MainActor in
                try? await Task.sleep(nanoseconds: 700_000_000)
                if !Task.isCancelled { flush() }
            }
        }
        if let text = body["copy"] as? String { UIPasteboard.general.string = text }
        if body["ready"] != nil { ready = true; announce(); report() }
        if body["reload"] != nil { waiting = nil; start() }
    }

    func flush() {
        guard let data = try? JSONEncoder().encode(saved) else { return }
        try? data.write(to: savedURL, options: .atomic)
    }

    // MARK: ملفات اللعبة

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        let url = task.request.url!
        let name = url.lastPathComponent
        guard let data = files[name] else {
            task.didFailWithError(URLError(.fileDoesNotExist))
            return
        }
        let types = ["html": "text/html; charset=utf-8", "js": "text/javascript; charset=utf-8", "woff2": "font/woff2",
                     "css": "text/css; charset=utf-8", "json": "application/json", "png": "image/png",
                     "jpg": "image/jpeg", "webp": "image/webp", "mp3": "audio/mpeg"]
        let headers = ["Content-Type": types[url.pathExtension] ?? "application/octet-stream",
                       "Content-Length": String(data.count), "Cache-Control": "no-store"]
        task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: headers)!)
        task.didReceive(data)
        task.didFinish()
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction) async -> WKNavigationActionPolicy {
        action.request.url?.scheme == "fazaa" ? .allow : .cancel
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { start() }
}
