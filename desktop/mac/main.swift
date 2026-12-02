// Scroll of Wisdom Reader for macOS.
// Select text in any app and press Control+Option+W (or right-click, Services, "Scroll of Wisdom").
// A small window then follows the mouse and flashes the selection one word at a time
// at 5 words per second. While it is up: arrow up and down change the speed (1 to 27 words per
// second, kept for next time), Space pauses, R starts again, arrow left and right jump by
// sentence, ? shows the keys and Escape closes it. The app stays in the menu bar.

import AppKit
import Carbon.HIToolbox
import ServiceManagement

// MARK: - Global hotkeys (Carbon: needs no permission and works whichever app has the keyboard)

let hotKeyEscape: UInt32 = 1, hotKeyRead: UInt32 = 2, hotKeyFaster: UInt32 = 3, hotKeySlower: UInt32 = 4
let hotKeyPause: UInt32 = 5, hotKeyRestart: UInt32 = 6, hotKeyNext: UInt32 = 7, hotKeyPrevious: UInt32 = 8
let hotKeyHelp: UInt32 = 9, hotKeyHelpGerman: UInt32 = 10
nonisolated(unsafe) var hotKeyHandler: ((UInt32) -> Void)?

func installHotKeyHandler() {
    var spec = EventTypeSpec(eventClass: OSType(kEventClassKeyboard), eventKind: UInt32(kEventHotKeyPressed))
    InstallEventHandler(GetApplicationEventTarget(), { _, event, _ in
        var id = EventHotKeyID()
        GetEventParameter(event, EventParamName(kEventParamDirectObject), EventParamType(typeEventHotKeyID),
                          nil, MemoryLayout<EventHotKeyID>.size, nil, &id)
        let pressed = id.id
        DispatchQueue.main.async { hotKeyHandler?(pressed) }
        return noErr
    }, 1, &spec, nil, nil)
}

func registerHotKey(key: Int, modifiers: Int, id: UInt32) -> EventHotKeyRef? {
    var ref: EventHotKeyRef?
    RegisterEventHotKey(UInt32(key), UInt32(modifiers), EventHotKeyID(signature: 0x534F5752, id: id),
                        GetApplicationEventTarget(), 0, &ref)
    return ref
}

let minWordsPerSecond = 1.0, maxWordsPerSecond = 27.0
/// The speed last chosen with the arrow keys, or 5 on first use.
nonisolated(unsafe) var wordsPerSecond: Double = {
    let saved = UserDefaults.standard.double(forKey: "wordsPerSecond")
    return saved >= minWordsPerSecond && saved <= maxWordsPerSecond ? saved.rounded() : 5.0
}()

// MARK: - Text

struct Token {
    let word: String
    let stop: Bool   // ends a sentence
    let soft: Bool   // ends in a comma-like mark
    let block: Bool  // ends a paragraph
}

func tokenize(_ text: String) -> [Token] {
    var out: [Token] = []
    for para in text.components(separatedBy: .newlines) {
        let words = para.components(separatedBy: .whitespaces).filter { !$0.isEmpty }
        for (i, w) in words.enumerated() {
            let last = i == words.count - 1
            let bare = w.trimmingCharacters(in: CharacterSet(charactersIn: "\"')]»“”’"))
            let stop = last || [".", "!", "?", "؟", "…"].contains { bare.hasSuffix($0) }
            let soft = [",", ";", ":", "،", "؛"].contains { w.hasSuffix($0) }
            out.append(Token(word: w, stop: stop, soft: soft, block: last))
        }
    }
    return out
}

func isWordChar(_ c: Character) -> Bool { c.isLetter || c.isNumber }

/// Index of the letter the eye should rest on: a little left of the middle.
func pivotIndex(_ chars: [Character]) -> Int {
    let n = chars.filter(isWordChar).count
    let offset = n <= 1 ? 0 : n <= 5 ? 1 : n <= 9 ? 2 : n <= 13 ? 3 : 4
    let lead = chars.prefix { !isWordChar($0) }.count
    return min(chars.count - 1, lead + offset)
}

func delay(for t: Token) -> Double {
    var d = 1.0 / wordsPerSecond
    if t.block { d *= 2.6 } else if t.stop { d *= 2.0 } else if t.soft { d *= 1.4 }
    if t.word.count > 9 { d *= 1.15 }
    return d
}

// MARK: - Drawing

let vowels = Set("aeiouyäöüàáâãåæèéêëìíîïòóôõøœùúûýÿAEIOUYÄÖÜاويىآ")
let colBackground = NSColor(srgbRed: 0.051, green: 0.078, blue: 0.141, alpha: 0.97)
let colLine = NSColor(srgbRed: 0.153, green: 0.196, blue: 0.310, alpha: 1)
let colConsonant = NSColor(srgbRed: 0.902, green: 0.922, blue: 0.961, alpha: 1)
let colVowel = NSColor(srgbRed: 0.424, green: 0.769, blue: 1.0, alpha: 1)
let colPivot = NSColor(srgbRed: 1.0, green: 0.706, blue: 0.329, alpha: 1)
let colMuted = NSColor(srgbRed: 0.557, green: 0.596, blue: 0.690, alpha: 1)

final class WordView: NSView {
    var word = "" { didSet { needsDisplay = true } }
    var progress: CGFloat = 0
    var finished = false
    var speed = 0 { didSet { needsDisplay = true } }
    var paused = false { didSet { needsDisplay = true } }
    var help = false { didSet { needsDisplay = true } }

    override func draw(_ dirtyRect: NSRect) {
        let b = bounds
        let box = NSBezierPath(roundedRect: b.insetBy(dx: 0.5, dy: 0.5), xRadius: 12, yRadius: 12)
        colBackground.setFill(); box.fill()
        colLine.setStroke(); box.lineWidth = 1; box.stroke()

        // the keys, in place of the word, while ? is on
        if help {
            let rows: [[(String, String)]] = [
                [("Esc", "schließen"), ("Leertaste", "Pause"), ("R", "von vorn")],
                [("↑ ↓", "Tempo"), ("← →", "Satz"), ("?", "Tasten")],
            ]
            let plain = NSFont.systemFont(ofSize: 13), bold = NSFont.systemFont(ofSize: 13, weight: .bold)
            for (r, row) in rows.enumerated() {
                let line = NSMutableAttributedString()
                for (i, entry) in row.enumerated() {
                    if i > 0 { line.append(NSAttributedString(string: "     ", attributes: [.font: plain])) }
                    line.append(NSAttributedString(string: entry.0 + "  ", attributes: [.font: bold, .foregroundColor: colPivot]))
                    line.append(NSAttributedString(string: entry.1, attributes: [.font: plain, .foregroundColor: colConsonant]))
                }
                let s = line.size()
                line.draw(at: NSPoint(x: (b.width - s.width) / 2, y: r == 0 ? b.height / 2 + 4 : b.height / 2 - 4 - s.height))
            }
            return
        }

        let pivotX = (b.width * 0.38).rounded()
        colLine.setFill()
        NSRect(x: pivotX - 1, y: b.height - 20, width: 2, height: 10).fill()
        NSRect(x: pivotX - 1, y: 12, width: 2, height: 10).fill()

        // progress along the bottom edge
        (finished ? colPivot : colVowel).setFill()
        NSRect(x: 12, y: 4, width: (b.width - 24) * progress, height: 2).fill()

        // the current speed (or that it is paused), small in the corner
        if speed > 0 {
            let label = NSAttributedString(string: paused ? "Pause" : "\(speed)/s",
                                           attributes: [.font: NSFont.systemFont(ofSize: 10), .foregroundColor: paused ? colPivot : colMuted])
            let s = label.size()
            label.draw(at: NSPoint(x: b.width - 12 - s.width, y: b.height - 9 - s.height))
        }

        let chars = Array(word)
        guard !chars.isEmpty else { return }
        let rtl = word.unicodeScalars.contains { (0x0590...0x08FF).contains($0.value) }
        let pivot = pivotIndex(chars)

        for size in [36.0, 32, 28, 24, 20, 17, 14, 12] as [CGFloat] {
            let font = NSFont.systemFont(ofSize: size, weight: .bold)
            let text = NSMutableAttributedString()
            var pivotStart = 0, pivotLength = 0
            for (i, c) in chars.enumerated() {
                let colour = i == pivot ? colPivot : vowels.contains(c) ? colVowel : colConsonant
                if i == pivot { pivotStart = text.length; pivotLength = String(c).utf16.count }
                text.append(NSAttributedString(string: String(c), attributes: [.font: font, .foregroundColor: colour]))
            }
            let total = text.size()
            var x: CGFloat
            if rtl {
                // joined scripts cannot be split at a letter; centre the whole word
                x = (b.width - total.width) / 2
            } else {
                let before = text.attributedSubstring(from: NSRange(location: 0, length: pivotStart)).size().width
                let own = text.attributedSubstring(from: NSRange(location: pivotStart, length: pivotLength)).size().width
                x = pivotX - before - own / 2
            }
            let fits = x >= 10 && x + total.width <= b.width - 10
            if fits || size == 12 {
                if !fits { x = max(10, min(x, b.width - 10 - total.width)) }
                text.draw(at: NSPoint(x: x, y: (b.height - total.height) / 2 + 1))
                return
            }
        }
    }
}

// MARK: - Reader

final class Reader {
    private let size = NSSize(width: 440, height: 104)
    private lazy var panel: NSPanel = {
        let p = NSPanel(contentRect: NSRect(origin: .zero, size: size),
                        styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        p.isOpaque = false
        p.backgroundColor = .clear
        p.hasShadow = true
        p.level = .popUpMenu
        p.ignoresMouseEvents = true          // never gets between the mouse and the page
        p.hidesOnDeactivate = false
        p.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary]
        p.contentView = view
        return p
    }()
    private let view = WordView()
    private var tokens: [Token] = []
    private var pos = 0
    private var acc = 0.0
    private var last = 0.0
    private var timer: Timer?
    private var keys: [EventHotKeyRef] = []
    private var pausedForHelp = false
    private(set) var active = false

    func start(_ text: String) {
        tokens = tokenize(text)
        guard !tokens.isEmpty else { return }
        pos = 0; acc = 0; last = CACurrentMediaTime(); active = true
        view.finished = false
        view.paused = false
        view.help = false
        pausedForHelp = false
        view.speed = Int(wordsPerSecond)
        show()
        follow()
        panel.orderFrontRegardless()
        // The reader's keys are taken system-wide only while the window is up. The question mark is
        // Shift with the slash key on English keyboards and Shift with the key right of 0 on German ones.
        if keys.isEmpty {
            let wanted: [(Int, Int, UInt32)] = [
                (kVK_Escape, 0, hotKeyEscape), (kVK_UpArrow, 0, hotKeyFaster), (kVK_DownArrow, 0, hotKeySlower),
                (kVK_Space, 0, hotKeyPause), (kVK_ANSI_R, 0, hotKeyRestart),
                (kVK_RightArrow, 0, hotKeyNext), (kVK_LeftArrow, 0, hotKeyPrevious),
                (kVK_ANSI_Slash, shiftKey, hotKeyHelp), (kVK_ANSI_Minus, shiftKey, hotKeyHelpGerman),
            ]
            for (key, modifiers, id) in wanted {
                if let ref = registerHotKey(key: key, modifiers: modifiers, id: id) { keys.append(ref) }
            }
        }
        timer?.invalidate()
        let t = Timer(timeInterval: 1.0 / 60.0, repeats: true) { [weak self] _ in self?.tick() }
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    private func show() {
        view.progress = tokens.count > 1 ? CGFloat(pos) / CGFloat(tokens.count - 1) : 1
        view.word = tokens[pos].word
    }

    private func tick() {
        follow()
        let now = CACurrentMediaTime()
        if view.paused { last = now; return }
        acc += min(now - last, 0.3)   // cap one step, so a stalled machine does not skip ahead
        last = now
        var moved = false
        while acc >= delay(for: tokens[pos]) {
            if pos == tokens.count - 1 {
                if !view.finished { view.finished = true; view.needsDisplay = true }
                acc = 0
                break
            }
            acc -= delay(for: tokens[pos])
            pos += 1
            moved = true
        }
        if moved { show() }
    }

    /// Space: pause or continue. Continuing gives the current word its full time again.
    func togglePause() {
        guard active, !view.finished else { return }
        view.help = false; pausedForHelp = false
        setPaused(!view.paused)
    }

    private func setPaused(_ paused: Bool) {
        view.paused = paused
        acc = 0; last = CACurrentMediaTime()
    }

    /// R: read again from the first word.
    func restart() {
        guard active else { return }
        view.help = false; pausedForHelp = false; view.paused = false
        jump(to: 0)
    }

    /// Arrow right: the first word of the next sentence.
    func nextSentence() {
        guard active else { return }
        var i = pos
        while i < tokens.count - 1 && !tokens[i].stop { i += 1 }
        jump(to: min(i + 1, tokens.count - 1))
    }

    /// Arrow left: the start of this sentence, or from its first word the start of the one before.
    func previousSentence() {
        guard active else { return }
        var i = pos - 1
        while i > 0 && !tokens[i - 1].stop { i -= 1 }
        jump(to: max(0, i))
    }

    private func jump(to index: Int) {
        pos = index; acc = 0; last = CACurrentMediaTime()
        view.finished = false
        show()
    }

    /// ?: show the keys. The reading pauses meanwhile and continues where it was.
    func toggleHelp() {
        guard active else { return }
        view.help.toggle()
        if view.help && !view.paused && !view.finished { pausedForHelp = true; setPaused(true) }
        else if !view.help && pausedForHelp { pausedForHelp = false; setPaused(false) }
    }

    /// Arrow up and down: one word per second faster or slower, kept for the next text.
    func changeSpeed(by step: Double) {
        guard active else { return }
        wordsPerSecond = max(minWordsPerSecond, min(maxWordsPerSecond, wordsPerSecond + step))
        UserDefaults.standard.set(wordsPerSecond, forKey: "wordsPerSecond")
        view.speed = Int(wordsPerSecond)
    }

    /// Keep the window just below and right of the pointer, inside the screen it is on.
    private func follow() {
        let m = NSEvent.mouseLocation
        var origin = NSPoint(x: m.x + 18, y: m.y - 22 - size.height)
        if let screen = NSScreen.screens.first(where: { $0.frame.contains(m) }) ?? NSScreen.main {
            let f = screen.visibleFrame
            if origin.x + size.width > f.maxX { origin.x = m.x - 18 - size.width }
            if origin.y < f.minY { origin.y = m.y + 22 }
            origin.x = max(f.minX, origin.x)
        }
        panel.setFrameOrigin(origin)
    }

    func stop() {
        timer?.invalidate(); timer = nil
        panel.orderOut(nil)
        for key in keys { UnregisterEventHotKey(key) }
        keys.removeAll()
        active = false
    }
}

// MARK: - App

final class AppDelegate: NSObject, NSApplicationDelegate {
    let reader = Reader()
    private var statusItem: NSStatusItem?
    private var readKey: EventHotKeyRef?

    func applicationDidFinishLaunching(_ note: Notification) {
        NSApp.servicesProvider = self
        NSUpdateDynamicServices()
        installHotKeyHandler()
        hotKeyHandler = { [weak self] id in
            if id == hotKeyEscape { self?.reader.stop() }
            else if id == hotKeyRead { self?.readByHotKey() }
            else if id == hotKeyFaster { self?.reader.changeSpeed(by: 1) }
            else if id == hotKeySlower { self?.reader.changeSpeed(by: -1) }
            else if id == hotKeyPause { self?.reader.togglePause() }
            else if id == hotKeyRestart { self?.reader.restart() }
            else if id == hotKeyNext { self?.reader.nextSentence() }
            else if id == hotKeyPrevious { self?.reader.previousSentence() }
            else if id == hotKeyHelp || id == hotKeyHelpGerman { self?.reader.toggleHelp() }
        }
        readKey = registerHotKey(key: kVK_ANSI_W, modifiers: controlKey | optionKey, id: hotKeyRead)
        buildMenu()

        let args = CommandLine.arguments
        if let i = args.firstIndex(of: "--text"), i + 1 < args.count {
            reader.start(args[i + 1])
            if let j = args.firstIndex(of: "--quit-after"), j + 1 < args.count, let s = Double(args[j + 1]) {
                DispatchQueue.main.asyncAfter(deadline: .now() + s) { NSApp.terminate(nil) }
            }
            return
        }
        // The hotkey fetches the selection with a simulated Cmd+C, which macOS allows only to apps
        // the user has approved under Accessibility. Ask once, right at the start.
        if !AXIsProcessTrusted() { askForAccess() }
    }

    private func buildMenu() {
        let item = NSStatusBar.system.statusItem(withLength: NSStatusItem.squareLength)
        if let icon = NSApp.applicationIconImage.copy() as? NSImage {
            icon.size = NSSize(width: 18, height: 18)
            item.button?.image = icon
        }
        let menu = NSMenu()
        menu.addItem(withTitle: "Text markieren, dann ⌃⌥W", action: nil, keyEquivalent: "")
        menu.addItem(withTitle: "Pfeil hoch / runter: schneller / langsamer", action: nil, keyEquivalent: "")
        menu.addItem(withTitle: "Leertaste: Pause · R: von vorn · Pfeil links / rechts: Satz", action: nil, keyEquivalent: "")
        menu.addItem(withTitle: "?: Tasten im Leser anzeigen", action: nil, keyEquivalent: "")
        menu.addItem(withTitle: "Escape schließt den Leser", action: nil, keyEquivalent: "")
        menu.addItem(.separator())
        let login = NSMenuItem(title: "Beim Anmelden starten", action: #selector(toggleLogin(_:)), keyEquivalent: "")
        login.target = self
        if #available(macOS 13.0, *) { login.state = SMAppService.mainApp.status == .enabled ? .on : .off } else { login.isHidden = true }
        menu.addItem(login)
        let quit = NSMenuItem(title: "Beenden", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "")
        menu.addItem(quit)
        item.menu = menu
        statusItem = item
    }

    @objc private func toggleLogin(_ sender: NSMenuItem) {
        guard #available(macOS 13.0, *) else { return }
        do {
            if SMAppService.mainApp.status == .enabled { try SMAppService.mainApp.unregister() }
            else { try SMAppService.mainApp.register() }
        } catch { NSSound.beep() }
        sender.state = SMAppService.mainApp.status == .enabled ? .on : .off
    }

    private func askForAccess() {
        let prompt = "AXTrustedCheckOptionPrompt" as CFString   // value of kAXTrustedCheckOptionPrompt
        _ = AXIsProcessTrustedWithOptions([prompt: true] as CFDictionary)
    }

    private func readByHotKey() {
        guard AXIsProcessTrusted() else {
            askForAccess()
            NSApp.activate(ignoringOtherApps: true)
            let a = NSAlert()
            a.messageText = "Scroll of Wisdom Reader braucht eine Freigabe"
            a.informativeText = "Damit ⌃⌥W den markierten Text holen kann, schalte die App einmal frei:\n\nSystemeinstellungen › Datenschutz & Sicherheit › Bedienungshilfen › ScrollOfWisdomReader einschalten.\n\nDanach ⌃⌥W noch einmal drücken. Der Weg über Rechtsklick › Dienste geht auch ohne Freigabe."
            a.runModal()
            return
        }
        if let text = copySelection(), !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            reader.start(text)
        } else {
            NSSound.beep()   // nothing was selected
        }
    }

    /// macOS has no general way to ask another app for its selection, so copy it and put the clipboard back.
    private func copySelection() -> String? {
        let board = NSPasteboard.general
        let before = board.string(forType: .string)
        let stamp = board.changeCount

        // Control and Option are still held from the hotkey; wait briefly for them to lift so the
        // other app sees a plain Cmd+C.
        let held: CGEventFlags = [.maskControl, .maskAlternate, .maskShift]
        var waited = 0
        while !CGEventSource.flagsState(.combinedSessionState).intersection(held).isEmpty && waited < 600 {
            usleep(10_000); waited += 10
        }
        let source = CGEventSource(stateID: .combinedSessionState)
        for down in [true, false] {
            let e = CGEvent(keyboardEventSource: source, virtualKey: CGKeyCode(kVK_ANSI_C), keyDown: down)
            e?.flags = .maskCommand
            e?.post(tap: .cghidEventTap)
        }
        waited = 0
        while board.changeCount == stamp && waited < 700 { usleep(5_000); waited += 5 }
        guard board.changeCount != stamp else { return nil }
        let text = board.string(forType: .string)

        if let old = before, old != text {
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) {
                board.clearContents()
                board.setString(old, forType: .string)
            }
        }
        return text
    }

    /// The Service entry point named in Info.plist (NSMessage = readSelection).
    @objc func readSelection(_ pboard: NSPasteboard, userData: String, error: AutoreleasingUnsafeMutablePointer<NSString>) {
        guard let text = pboard.string(forType: .string),
              !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { return }
        reader.start(text)
    }
}

let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
app.setActivationPolicy(.accessory)
app.run()
