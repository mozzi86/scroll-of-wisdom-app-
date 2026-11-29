// Share extension: mark text in any app, tap Share, choose "Scroll of Wisdom".
// The reader opens at once with that text, 5 words per second. One tap closes it.

import UIKit
import WebKit
import UniformTypeIdentifiers

@objc(ShareViewController)
final class ShareViewController: UIViewController, WKScriptMessageHandler, WKNavigationDelegate {
    private var web: WKWebView!
    private var sharedText: String?
    private var pageReady = false
    private var started = false

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .systemBackground

        let config = WKWebViewConfiguration()
        // The page reports full-screen reading through window.Android.setFullscreen; closing it ends the share.
        let bridge = "window.Android = { setFullscreen: function(on){ window.webkit.messageHandlers.fullscreen.postMessage(!!on) } };"
        config.userContentController.addUserScript(WKUserScript(source: bridge, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        config.userContentController.add(self, name: "fullscreen")

        web = WKWebView(frame: view.bounds, configuration: config)
        web.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        web.isOpaque = false
        web.backgroundColor = .clear
        web.navigationDelegate = self
        view.addSubview(web)
        if let page = Bundle.main.url(forResource: "index", withExtension: "html") {
            web.loadFileURL(page, allowingReadAccessTo: page.deletingLastPathComponent())
        }
        collectText()
    }

    /// Gathers the shared text: plain-text attachments first, the item's own text as a fallback.
    private func collectText() {
        let items = (extensionContext?.inputItems as? [NSExtensionItem]) ?? []
        let fallback = items.compactMap { $0.attributedContentText?.string }.joined(separator: "\n")
        let providers = items.flatMap { $0.attachments ?? [] }
            .filter { $0.hasItemConformingToTypeIdentifier(UTType.plainText.identifier) }
        guard !providers.isEmpty else { finishCollecting(fallback); return }

        var parts = [String](repeating: "", count: providers.count)
        let group = DispatchGroup()
        for (i, provider) in providers.enumerated() {
            group.enter()
            provider.loadItem(forTypeIdentifier: UTType.plainText.identifier, options: nil) { value, _ in
                if let s = value as? String { parts[i] = s }
                else if let d = value as? Data, let s = String(data: d, encoding: .utf8) { parts[i] = s }
                group.leave()
            }
        }
        group.notify(queue: .main) {
            let joined = parts.filter { !$0.isEmpty }.joined(separator: "\n")
            self.finishCollecting(joined.isEmpty ? fallback : joined)
        }
    }

    private func finishCollecting(_ text: String) {
        guard !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { close(); return }
        sharedText = text
        startIfReady()
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        pageReady = true
        startIfReady()
    }

    private func startIfReady() {
        guard pageReady, !started, let text = sharedText,
              let data = try? JSONSerialization.data(withJSONObject: [text]),
              let json = String(data: data, encoding: .utf8) else { return }
        started = true
        web.evaluateJavaScript("window.readExternal(\(json)[0])")
    }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        if started, (message.body as? Bool) == false { close() }   // the reader's full screen was closed by a tap
    }

    private func close() {
        extensionContext?.completeRequest(returningItems: nil)
    }
}
