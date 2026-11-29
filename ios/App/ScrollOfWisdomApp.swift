// Scroll of Wisdom for iPhone and iPad: shows the bundled reader page (index.html) full-window.

import SwiftUI
import WebKit

@main
struct ScrollOfWisdomApp: App {
    @State private var fullscreen = false

    var body: some Scene {
        WindowGroup {
            ReaderView(fullscreen: $fullscreen)
                .background(Color("PageBackground").ignoresSafeArea())
                .statusBarHidden(fullscreen)
                .persistentSystemOverlays(fullscreen ? .hidden : .automatic)
                .onAppear { UIApplication.shared.isIdleTimerDisabled = true }   // the reader is watched, not touched
        }
    }
}

struct ReaderView: UIViewRepresentable {
    @Binding var fullscreen: Bool

    func makeCoordinator() -> Coordinator { Coordinator(fullscreen: $fullscreen) }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        // The page tells its host when full-screen reading opens or closes through window.Android.setFullscreen,
        // the same hook the Android app provides.
        let bridge = "window.Android = { setFullscreen: function(on){ window.webkit.messageHandlers.fullscreen.postMessage(!!on) } };"
        config.userContentController.addUserScript(WKUserScript(source: bridge, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        config.userContentController.add(context.coordinator, name: "fullscreen")

        let web = WKWebView(frame: .zero, configuration: config)
        web.isOpaque = false
        web.backgroundColor = .clear
        web.scrollView.backgroundColor = .clear
        web.navigationDelegate = context.coordinator
        if let page = Bundle.main.url(forResource: "index", withExtension: "html") {
            web.loadFileURL(page, allowingReadAccessTo: page.deletingLastPathComponent())
        }
        return web
    }

    func updateUIView(_ view: WKWebView, context: Context) {}

    final class Coordinator: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
        @Binding var fullscreen: Bool
        init(fullscreen: Binding<Bool>) { _fullscreen = fullscreen }

        func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
            fullscreen = (message.body as? Bool) ?? false
        }

        // Links that leave the bundled page open in Safari.
        func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                     decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            if let url = action.request.url, url.scheme == "http" || url.scheme == "https", action.navigationType == .linkActivated {
                UIApplication.shared.open(url)
                decisionHandler(.cancel)
            } else {
                decisionHandler(.allow)
            }
        }
    }
}
