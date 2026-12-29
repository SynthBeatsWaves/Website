import UIKit
import WebKit
import AVFoundation

@main
final class App: UIResponder, UIApplicationDelegate {
    var window: UIWindow?
    func application(_ application: UIApplication, didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        let root = UIWindow(frame: UIScreen.main.bounds)
        root.rootViewController = Player()
        window = root
        root.makeKeyAndVisible()
        return true
    }
}
struct Track: Decodable { let file: String; let title: String }

final class Player: UIViewController, WKScriptMessageHandler, WKNavigationDelegate {
    let folder = Bundle.main.bundleURL.appendingPathComponent("library")
    var tracks = [Track]()
    let audio = AVPlayer()
    var observer: NSKeyValueObservation?
    var browser: WKWebView!
    var clock: Any?
    override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }
    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(red:0.03,green:0.03,blue:0.08,alpha:1)
        let config = WKWebViewConfiguration()
        config.userContentController.add(self,name:"sbw")
        browser = WKWebView(frame:.zero,configuration:config)
        browser.navigationDelegate = self
        browser.isOpaque = false
        browser.scrollView.contentInsetAdjustmentBehavior = .never
        browser.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(browser)
        let safe = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([browser.leadingAnchor.constraint(equalTo:safe.leadingAnchor),browser.trailingAnchor.constraint(equalTo:safe.trailingAnchor),browser.topAnchor.constraint(equalTo:safe.topAnchor),browser.bottomAnchor.constraint(equalTo:safe.bottomAnchor)])
        do {
            tracks = try JSONDecoder().decode([Track].self,from: Data(contentsOf:folder.appendingPathComponent("tracks.json")))
            try AVAudioSession.sharedInstance().setCategory(.playback)
        } catch { print(error) }
        browser.loadFileURL(folder.appendingPathComponent("index.html"),allowingReadAccessTo:folder)
        NotificationCenter.default.addObserver(self, selector:#selector(completed(_:)),name:.AVPlayerItemDidPlayToEndTime, object:nil)
        clock = Timer.scheduledTimer(withTimeInterval:0.25,repeats:true){[weak self] _ in
            guard let s=self,s.audio.currentItem != nil else{return}
            let time=s.audio.currentTime().seconds
            if time.isFinite {s.js("tick(\(Int(time*1000)),\(s.audio.timeControlStatus == .playing))")}
        }
    }
    func js(_ code:String) { browser.evaluateJavaScript(code,completionHandler:nil) }
    @objc func completed(_ note:Notification){
        if let item = note.object as? AVPlayerItem, item === audio.currentItem {js("ended()")}
    }
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,decisionHandler: @escaping (WKNavigationActionPolicy)->Void){
        decisionHandler(action.request.url?.isFileURL == true ? .allow : .cancel)
    }
    func userContentController(_ controller: WKUserContentController,didReceive message: WKScriptMessage) {
        guard message.frameInfo.isMainFrame, let body = message.body as? [String:Any],
              let i = body["i"] as? Int, tracks.indices.contains(i),
              let op = body["op"] as? String, let arg = body["arg"] as? String else{return}
        let t = tracks[i], file = folder.appendingPathComponent(t.file)
        switch op {
        case "local","stream":
            let url = op == "local" ? file : URL(string:"https://synthbeatswaves.netlify.app/"+t.file)!
            let item = AVPlayerItem(url:url)
            observer=item.observe(\.status,options:[.new]) { [weak self] obj,_ in
                if obj.status == .failed { DispatchQueue.main.async { self?.js("report('Playback failed. Try the offline copy.')") } }
            }
            audio.replaceCurrentItem(with:item)
            audio.play()
        case "pause": audio.pause()
        case "resume": audio.play()
        case "seek": audio.seek(to:CMTime(value:Int64(arg) ?? 0,timescale:1000))
        case "link": if let url=URL(string:arg),url.scheme=="https"{UIApplication.shared.open(url)}
        case "export":
            let picker=UIDocumentPickerViewController(forExporting:[file],asCopy:true)
            present(picker,animated:true)
        default: break
        }
    }
}
