#if !targetEnvironment(macCatalyst)
import SafariServices
#endif
import SwiftUI
import WebKit

/// Links to Chabad.org's Interactive Torah Trainer for full-parsha aliyot.
/// IDs come from Resources/chabad.json (built by scripts/make_chabad.py).
/// We only link out; no Chabad audio is downloaded or embedded.
enum ChabadTrainer {
    private struct File: Decodable {
        let url: String
        let aliyot: [String: [String: String]]   // Hebcal parsha -> n -> hash fragment
    }

    private static let file: File? = {
        guard let url = Bundle.main.url(forResource: "chabad", withExtension: "json"),
              let data = try? Data(contentsOf: url) else { return nil }
        return try? JSONDecoder().decode(File.self, from: data)
    }()

    /// The trainer set to this parsha and aliyah, or nil if Chabad has no recording
    /// (a triennial reading, a haftarah, or a special maftir like Shabbat Shekalim).
    static func url(for target: ReadingTarget) -> URL? {
        guard target.fullParsha, target.passage.isTorah,
              let parsha = target.shabbat?.parsha, let file else { return nil }
        if let reason = target.reason, !reason.hasPrefix("some sources") { return nil }
        let n = target.slotLabel == "Maftir" ? "M"
            : String(target.slotLabel.split(separator: " ").last ?? "")
        guard let fragment = file.aliyot[parsha]?[n] else { return nil }
        return URL(string: "\(file.url)#\(fragment)")
    }
}

/// In-app Safari, for presenting as a sheet on iPhone, iPad and Mac.
#if targetEnvironment(macCatalyst)
// SFSafariViewController doesn't exist in the native Mac build; use a web view.
struct SafariView: UIViewRepresentable {
    let url: URL
    func makeUIView(context: Context) -> WKWebView {
        let view = WKWebView()
        view.load(URLRequest(url: url))
        return view
    }
    func updateUIView(_ view: WKWebView, context: Context) {}
}
#else
struct SafariView: UIViewControllerRepresentable {
    let url: URL
    func makeUIViewController(context: Context) -> SFSafariViewController { SFSafariViewController(url: url) }
    func updateUIViewController(_ controller: SFSafariViewController, context: Context) {}
}
#endif

