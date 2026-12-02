// Scroll of Wisdom Reader for Windows.
// Select text in any program and press Ctrl+Alt+W. A small window appears at the mouse pointer
// and flashes the selection one word at a time, 5 words per second. While it is up: arrow up and
// down change the speed (1 to 27 words per second, kept for next time), Space pauses, R starts again,
// arrow left and right jump by sentence, ? shows the keys and Escape closes it.
// The program sits in the notification area (tray); right-click its icon to quit.
//
// Written for the C# 5 compiler that ships with every Windows (see build.bat), so no newer syntax.

using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

namespace ScrollOfWisdomReader
{
    static class Native
    {
        [DllImport("user32.dll")] public static extern bool RegisterHotKey(IntPtr hWnd, int id, uint modifiers, uint vk);
        [DllImport("user32.dll")] public static extern bool UnregisterHotKey(IntPtr hWnd, int id);
        [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int vk);
        [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
        [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
        // Which key and modifiers type a character on the current keyboard layout (-1: none).
        [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern short VkKeyScan(char ch);

        public const int WM_HOTKEY = 0x0312;
        public const uint MOD_ALT = 1, MOD_CONTROL = 2, MOD_SHIFT = 4, MOD_NOREPEAT = 0x4000;
        public const int VK_SHIFT = 0x10, VK_CONTROL = 0x11, VK_MENU = 0x12, VK_ESCAPE = 0x1B, VK_SPACE = 0x20, VK_LEFT = 0x25, VK_UP = 0x26, VK_RIGHT = 0x27, VK_DOWN = 0x28, VK_C = 0x43, VK_R = 0x52, VK_W = 0x57;
        public const uint KEYUP = 2;

        [DllImport("user32.dll")] public static extern uint GetClipboardSequenceNumber();
        [DllImport("user32.dll")] static extern bool OpenClipboard(IntPtr owner);
        [DllImport("user32.dll")] static extern bool CloseClipboard();
        [DllImport("user32.dll")] static extern IntPtr GetClipboardData(uint format);
        [DllImport("kernel32.dll")] static extern IntPtr GlobalLock(IntPtr handle);
        [DllImport("kernel32.dll")] static extern bool GlobalUnlock(IntPtr handle);

        // Reads clipboard text directly. The .NET Clipboard class retries for a full second whenever
        // another program is holding the clipboard, which made the reader slow to appear.
        public static string ReadClipboardText()
        {
            for (int attempt = 0; attempt < 25; attempt++)
            {
                if (OpenClipboard(IntPtr.Zero))
                {
                    try
                    {
                        IntPtr handle = GetClipboardData(13); // CF_UNICODETEXT
                        if (handle == IntPtr.Zero) return null;
                        IntPtr pointer = GlobalLock(handle);
                        if (pointer == IntPtr.Zero) return null;
                        try { return Marshal.PtrToStringUni(pointer); }
                        finally { GlobalUnlock(handle); }
                    }
                    finally { CloseClipboard(); }
                }
                Thread.Sleep(8);
            }
            return null;
        }

        public static bool IsDown(int vk) { return (GetAsyncKeyState(vk) & 0x8000) != 0; }
    }

    class Token
    {
        public string Word;
        public bool Stop;   // ends a sentence
        public bool Soft;   // ends in a comma-like mark
        public bool Block;  // ends a paragraph
    }

    static class Words
    {
        public const int MinSpeed = 1, MaxSpeed = 27;
        public static int WordsPerSecond = 5;
        const string OwnKey = @"Software\ScrollOfWisdomReader";

        // The speed last chosen with the arrow keys, kept in the registry next to the autostart setting.
        public static void LoadSpeed()
        {
            try
            {
                using (RegistryKey k = Registry.CurrentUser.OpenSubKey(OwnKey))
                {
                    object v = k == null ? null : k.GetValue("WordsPerSecond");
                    if (v is int && (int)v >= MinSpeed && (int)v <= MaxSpeed) WordsPerSecond = (int)v;
                }
            }
            catch (Exception) { }
        }

        public static void ChangeSpeed(int step)
        {
            WordsPerSecond = Math.Max(MinSpeed, Math.Min(MaxSpeed, WordsPerSecond + step));
            try { using (RegistryKey k = Registry.CurrentUser.CreateSubKey(OwnKey)) k.SetValue("WordsPerSecond", WordsPerSecond, RegistryValueKind.DWord); }
            catch (Exception) { }
        }
        const string Vowels = "aeiouyäöüàáâãåæèéêëìíîïòóôõøœùúûýÿAEIOUYÄÖÜ";

        public static List<Token> Tokenize(string text)
        {
            List<Token> list = new List<Token>();
            string[] paras = text.Split(new char[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries);
            foreach (string para in paras)
            {
                string[] words = para.Split(new char[] { ' ', '\t', ' ' }, StringSplitOptions.RemoveEmptyEntries);
                for (int i = 0; i < words.Length; i++)
                {
                    string w = words[i];
                    bool last = i == words.Length - 1;
                    string bare = w.TrimEnd('"', '\'', ')', ']', '»', '“', '”', '’');
                    Token t = new Token();
                    t.Word = w;
                    t.Block = last;
                    t.Stop = last || bare.EndsWith(".") || bare.EndsWith("!") || bare.EndsWith("?") || bare.EndsWith("؟") || bare.EndsWith("…");
                    t.Soft = w.EndsWith(",") || w.EndsWith(";") || w.EndsWith(":") || w.EndsWith("،") || w.EndsWith("؛");
                    list.Add(t);
                }
            }
            return list;
        }

        public static double DelayMs(Token t)
        {
            double d = 1000.0 / WordsPerSecond;
            if (t.Block) d *= 2.6; else if (t.Stop) d *= 2.0; else if (t.Soft) d *= 1.4;
            if (t.Word.Length > 9) d *= 1.15;
            return d;
        }

        public static bool IsVowel(char c) { return Vowels.IndexOf(c) >= 0; }

        // Index of the letter the eye should rest on: a little left of the middle.
        public static int PivotIndex(string w)
        {
            int n = 0, lead = 0;
            bool seen = false;
            foreach (char c in w)
            {
                if (char.IsLetterOrDigit(c)) { n++; seen = true; }
                else if (!seen) lead++;
            }
            int offset = n <= 1 ? 0 : n <= 5 ? 1 : n <= 9 ? 2 : n <= 13 ? 3 : 4;
            return Math.Min(w.Length - 1, lead + offset);
        }

        public static bool IsRightToLeft(string w)
        {
            foreach (char c in w) if (c >= 0x0590 && c <= 0x08FF) return true;
            return false;
        }
    }

    // The small window at the mouse pointer. It never takes the keyboard away from the program underneath.
    class Popup : Form
    {
        static readonly Color Background = Color.FromArgb(13, 20, 36);
        static readonly Color Line = Color.FromArgb(39, 50, 79);
        static readonly Color Consonant = Color.FromArgb(230, 235, 245);
        static readonly Color Vowel = Color.FromArgb(108, 196, 255);
        static readonly Color Pivot = Color.FromArgb(255, 180, 84);
        static readonly Color Muted = Color.FromArgb(142, 152, 176);

        List<Token> tokens = new List<Token>();
        int pos;
        double acc;
        bool finished, paused, help, pausedForHelp;
        readonly Stopwatch clock = new Stopwatch();
        long lastMs;
        readonly System.Windows.Forms.Timer timer = new System.Windows.Forms.Timer();
        float scale = 1f;

        public Popup()
        {
            FormBorderStyle = FormBorderStyle.None;
            ShowInTaskbar = false;
            TopMost = true;
            StartPosition = FormStartPosition.Manual;
            BackColor = Background;
            DoubleBuffered = true;
            using (Graphics g = CreateGraphics()) scale = g.DpiX / 96f;
            Size = new Size((int)(440 * scale), (int)(104 * scale));
            using (GraphicsPath path = Rounded(new Rectangle(0, 0, Width, Height), (int)(12 * scale)))
                Region = new Region(path);
            timer.Interval = 15;
            timer.Tick += delegate { Step(); };
        }

        protected override bool ShowWithoutActivation { get { return true; } }

        protected override CreateParams CreateParams
        {
            get
            {
                CreateParams p = base.CreateParams;
                p.ExStyle |= 0x08000000 | 0x00000080 | 0x00000008; // no-activate, tool window, topmost
                return p;
            }
        }

        public bool Reading { get { return Visible; } }

        public void Start(string text)
        {
            tokens = Words.Tokenize(text);
            if (tokens.Count == 0) return;
            pos = 0; acc = 0; finished = false; paused = false; help = false; pausedForHelp = false;
            clock.Restart(); lastMs = 0;
            Follow();
            Show();
            timer.Start();
            Invalidate();
        }

        public void Stop()
        {
            timer.Stop();
            Hide();
        }

        // The speed is drawn in the corner, so a change must repaint.
        public void SpeedChanged() { if (Visible) Invalidate(); }

        // Space: pause or continue. Continuing gives the current word its full time again.
        public void TogglePause()
        {
            if (!Visible || finished) return;
            help = false; pausedForHelp = false;
            SetPaused(!paused);
        }

        void SetPaused(bool value)
        {
            paused = value;
            acc = 0; lastMs = clock.ElapsedMilliseconds;
            Invalidate();
        }

        // R: read again from the first word.
        public void Restart()
        {
            if (!Visible) return;
            help = false; pausedForHelp = false; paused = false;
            Jump(0);
        }

        // Arrow right: the first word of the next sentence.
        public void NextSentence()
        {
            if (!Visible) return;
            int i = pos;
            while (i < tokens.Count - 1 && !tokens[i].Stop) i++;
            Jump(Math.Min(i + 1, tokens.Count - 1));
        }

        // Arrow left: the start of this sentence, or from its first word the start of the one before.
        public void PreviousSentence()
        {
            if (!Visible) return;
            int i = pos - 1;
            while (i > 0 && !tokens[i - 1].Stop) i--;
            Jump(Math.Max(0, i));
        }

        void Jump(int index)
        {
            pos = index; acc = 0; finished = false;
            lastMs = clock.ElapsedMilliseconds;
            Invalidate();
        }

        // ?: show the keys. The reading pauses meanwhile and continues where it was.
        public void ToggleHelp()
        {
            if (!Visible) return;
            help = !help;
            if (help && !paused && !finished) { pausedForHelp = true; SetPaused(true); }
            else if (!help && pausedForHelp) { pausedForHelp = false; SetPaused(false); }
            Invalidate();
        }

        void Step()
        {
            Follow();
            long now = clock.ElapsedMilliseconds;
            if (paused) { lastMs = now; return; }
            acc += Math.Min(now - lastMs, 300); // cap one step, so a stalled machine does not skip ahead
            lastMs = now;
            bool moved = false;
            while (acc >= Words.DelayMs(tokens[pos]))
            {
                if (pos == tokens.Count - 1)
                {
                    if (!finished) { finished = true; moved = true; }
                    acc = 0;
                    break;
                }
                acc -= Words.DelayMs(tokens[pos]);
                pos++;
                moved = true;
            }
            if (moved) Invalidate();
        }

        // Keep the window just below and right of the pointer, inside the screen it is on.
        void Follow()
        {
            Point m = Cursor.Position;
            Rectangle area = Screen.FromPoint(m).WorkingArea;
            int gap = (int)(18 * scale);
            int x = m.X + gap, y = m.Y + gap + (int)(4 * scale);
            if (x + Width > area.Right) x = m.X - gap - Width;
            if (y + Height > area.Bottom) y = m.Y - gap - Height;
            if (x < area.Left) x = area.Left;
            if (y < area.Top) y = area.Top;
            if (Left != x || Top != y) Location = new Point(x, y);
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            Graphics g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
            int w = ClientSize.Width, h = ClientSize.Height;
            int pivotX = (int)(w * 0.38f);
            int pad = (int)(12 * scale);

            // the keys, in place of the word, while ? is on
            if (help)
            {
                string[][] rows = new string[][] {
                    new string[] { "Esc", "schließen", "Leertaste", "Pause", "R", "von vorn" },
                    new string[] { "\u2191 \u2193", "Tempo", "\u2190 \u2192", "Satz", "?", "Tasten" } };
                using (Font plain = new Font("Segoe UI", 9.5f, FontStyle.Regular, GraphicsUnit.Point))
                using (Font bold = new Font("Segoe UI", 9.5f, FontStyle.Bold, GraphicsUnit.Point))
                using (Brush keyBrush = new SolidBrush(Pivot))
                using (Brush labelBrush = new SolidBrush(Consonant))
                {
                    float lineHeight = plain.GetHeight(g), gap = 14 * scale, inner = 5 * scale;
                    for (int r = 0; r < rows.Length; r++)
                    {
                        float total = 0;
                        for (int i = 0; i < rows[r].Length; i += 2)
                            total += g.MeasureString(rows[r][i], bold).Width + inner + g.MeasureString(rows[r][i + 1], plain).Width + (i > 0 ? gap : 0);
                        float x = (w - total) / 2f;
                        float y = r == 0 ? h / 2f - lineHeight - 2 * scale : h / 2f + 2 * scale;
                        for (int i = 0; i < rows[r].Length; i += 2)
                        {
                            if (i > 0) x += gap;
                            g.DrawString(rows[r][i], bold, keyBrush, x, y);
                            x += g.MeasureString(rows[r][i], bold).Width + inner;
                            g.DrawString(rows[r][i + 1], plain, labelBrush, x, y);
                            x += g.MeasureString(rows[r][i + 1], plain).Width;
                        }
                    }
                }
                return;
            }

            using (Brush line = new SolidBrush(Line))
            {
                g.FillRectangle(line, pivotX - 1, pad, 2, (int)(10 * scale));
                g.FillRectangle(line, pivotX - 1, h - pad - (int)(10 * scale), 2, (int)(10 * scale));
            }
            float progress = tokens.Count > 1 ? (float)pos / (tokens.Count - 1) : 1f;
            using (Brush bar = new SolidBrush(finished ? Pivot : Vowel))
                g.FillRectangle(bar, pad, h - (int)(6 * scale), (w - 2 * pad) * progress, Math.Max(2, (int)(2 * scale)));

            // the current speed (or that it is paused), small in the corner
            using (Font small = new Font("Segoe UI", 7.5f, FontStyle.Regular, GraphicsUnit.Point))
            using (Brush muted = new SolidBrush(paused ? Pivot : Muted))
            {
                string label = paused ? "Pause" : Words.WordsPerSecond + "/s";
                float labelWidth = g.MeasureString(label, small).Width;
                g.DrawString(label, small, muted, w - pad - labelWidth, (int)(6 * scale));
            }

            if (tokens.Count == 0) return;
            string word = tokens[pos].Word;
            bool rtl = Words.IsRightToLeft(word);
            int pivot = Words.PivotIndex(word);

            using (StringFormat format = (StringFormat)StringFormat.GenericTypographic.Clone())
            {
                format.FormatFlags |= StringFormatFlags.MeasureTrailingSpaces | StringFormatFlags.NoWrap;
                float[] sizes = new float[] { 27f, 24f, 21f, 18f, 15f, 13f, 11f, 9f };
                for (int s = 0; s < sizes.Length; s++)
                {
                    using (Font font = new Font("Segoe UI", sizes[s], FontStyle.Bold, GraphicsUnit.Point))
                    {
                        float total = g.MeasureString(word, font, PointF.Empty, format).Width;
                        float height = font.GetHeight(g);
                        float top = (h - height) / 2f - scale;
                        float x;
                        if (rtl)
                        {
                            // joined scripts cannot be split at a letter; centre the whole word
                            x = (w - total) / 2f;
                        }
                        else
                        {
                            float before = g.MeasureString(word.Substring(0, pivot), font, PointF.Empty, format).Width;
                            float through = g.MeasureString(word.Substring(0, pivot + 1), font, PointF.Empty, format).Width;
                            x = pivotX - (before + through) / 2f;
                        }
                        bool fits = x >= pad && x + total <= w - pad;
                        if (!fits && s < sizes.Length - 1) continue;
                        if (!fits) x = Math.Max(pad, Math.Min(x, w - pad - total));

                        if (rtl)
                        {
                            using (Brush b = new SolidBrush(Consonant)) g.DrawString(word, font, b, x, top, format);
                        }
                        else
                        {
                            for (int i = 0; i < word.Length; i++)
                            {
                                float offset = g.MeasureString(word.Substring(0, i), font, PointF.Empty, format).Width;
                                Color colour = i == pivot ? Pivot : Words.IsVowel(word[i]) ? Vowel : Consonant;
                                using (Brush b = new SolidBrush(colour))
                                    g.DrawString(word.Substring(i, 1), font, b, x + offset, top, format);
                            }
                        }
                        return;
                    }
                }
            }
        }

        static GraphicsPath Rounded(Rectangle r, int radius)
        {
            int d = radius * 2;
            GraphicsPath path = new GraphicsPath();
            path.AddArc(r.X, r.Y, d, d, 180, 90);
            path.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            path.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
            path.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
            path.CloseFigure();
            return path;
        }
    }

    // Invisible window that owns the hotkeys and the tray icon.
    class Host : Form
    {
        const int HotkeyRead = 1, HotkeyEscape = 2, HotkeyFaster = 3, HotkeySlower = 4;
        const int HotkeyPause = 5, HotkeyRestart = 6, HotkeyNext = 7, HotkeyPrevious = 8, HotkeyHelp = 9;
        readonly Popup popup = new Popup();
        readonly NotifyIcon tray = new NotifyIcon();
        readonly List<int> readingKeys = new List<int>(); // hotkeys held only while the reader is up

        public Host()
        {
            ShowInTaskbar = false;
            FormBorderStyle = FormBorderStyle.FixedToolWindow;
            Opacity = 0;
            IntPtr handle = Handle; // create the window handle without ever showing the form

            ContextMenuStrip menu = new ContextMenuStrip();
            menu.Items.Add("Scroll of Wisdom Reader").Enabled = false;
            menu.Items.Add("Text markieren, dann Strg+Alt+W").Enabled = false;
            menu.Items.Add("Pfeil hoch / runter: schneller / langsamer").Enabled = false;
            menu.Items.Add("Leertaste: Pause, R: von vorn, Pfeil links / rechts: Satz").Enabled = false;
            menu.Items.Add("?: Tasten im Leser anzeigen").Enabled = false;
            menu.Items.Add(new ToolStripSeparator());
            if (!Autostart.SwitchedOff()) Autostart.Set(true); // on by default; the menu item turns it off for good
            ToolStripMenuItem auto = new ToolStripMenuItem("Mit Windows starten");
            auto.Checked = Autostart.IsOn();
            auto.Click += delegate { Autostart.Set(!auto.Checked); auto.Checked = Autostart.IsOn(); };
            menu.Items.Add(auto);
            menu.Items.Add("Beenden", null, delegate { Application.Exit(); });
            try { tray.Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } // the scroll logo built into the exe
            catch (Exception) { tray.Icon = SystemIcons.Information; }
            tray.Text = "Scroll of Wisdom Reader (Strg+Alt+W)";
            tray.ContextMenuStrip = menu;
            tray.Visible = true;

            if (Native.RegisterHotKey(handle, HotkeyRead, Native.MOD_CONTROL | Native.MOD_ALT | Native.MOD_NOREPEAT, (uint)Native.VK_W))
                tray.ShowBalloonTip(4000, "Scroll of Wisdom Reader", "Text markieren und Strg+Alt+W drücken. Escape schließt den Leser.", ToolTipIcon.Info);
            else
                tray.ShowBalloonTip(6000, "Scroll of Wisdom Reader", "Strg+Alt+W ist schon von einem anderen Programm belegt, der Leser kann nicht starten.", ToolTipIcon.Warning);
        }

        protected override void SetVisibleCore(bool value) { base.SetVisibleCore(false); }

        protected override void WndProc(ref Message m)
        {
            if (m.Msg == Native.WM_HOTKEY)
            {
                int id = m.WParam.ToInt32();
                if (id == HotkeyRead) Read();
                else if (id == HotkeyEscape) Close_();
                else if (id == HotkeyFaster) { Words.ChangeSpeed(1); popup.SpeedChanged(); }
                else if (id == HotkeySlower) { Words.ChangeSpeed(-1); popup.SpeedChanged(); }
                else if (id == HotkeyPause) popup.TogglePause();
                else if (id == HotkeyRestart) popup.Restart();
                else if (id == HotkeyNext) popup.NextSentence();
                else if (id == HotkeyPrevious) popup.PreviousSentence();
                else if (id == HotkeyHelp) popup.ToggleHelp();
            }
            base.WndProc(ref m);
        }

        void Read()
        {
            string text = CopySelection();
            if (string.IsNullOrWhiteSpace(text))
            {
                tray.ShowBalloonTip(3000, "Scroll of Wisdom Reader", "Es ist kein Text markiert.", ToolTipIcon.Info);
                return;
            }
            popup.Start(text);
            // The reader's keys are taken system-wide while it is up, so they work whichever program has the keyboard.
            if (popup.Reading) TakeReadingKeys();
        }

        void Close_()
        {
            popup.Stop();
            ReleaseReadingKeys();
        }

        void TakeKey(int id, uint modifiers, int vk)
        {
            if (!readingKeys.Contains(id) && Native.RegisterHotKey(Handle, id, modifiers, (uint)vk)) readingKeys.Add(id);
        }

        void TakeReadingKeys()
        {
            TakeKey(HotkeyEscape, Native.MOD_NOREPEAT, Native.VK_ESCAPE);
            // The speed arrows without MOD_NOREPEAT, so holding one keeps changing the speed.
            TakeKey(HotkeyFaster, 0, Native.VK_UP);
            TakeKey(HotkeySlower, 0, Native.VK_DOWN);
            TakeKey(HotkeyPause, Native.MOD_NOREPEAT, Native.VK_SPACE);
            TakeKey(HotkeyRestart, Native.MOD_NOREPEAT, Native.VK_R);
            TakeKey(HotkeyNext, Native.MOD_NOREPEAT, Native.VK_RIGHT);
            TakeKey(HotkeyPrevious, Native.MOD_NOREPEAT, Native.VK_LEFT);
            // The question mark sits on a different key in every keyboard layout, so ask Windows where it is.
            short scan = Native.VkKeyScan('?');
            if (scan != -1)
            {
                uint modifiers = Native.MOD_NOREPEAT;
                if ((scan & 0x100) != 0) modifiers |= Native.MOD_SHIFT;
                if ((scan & 0x200) != 0) modifiers |= Native.MOD_CONTROL;
                if ((scan & 0x400) != 0) modifiers |= Native.MOD_ALT;
                TakeKey(HotkeyHelp, modifiers, scan & 0xFF);
            }
        }

        void ReleaseReadingKeys()
        {
            foreach (int id in readingKeys) Native.UnregisterHotKey(Handle, id);
            readingKeys.Clear();
        }

        // Windows has no way to ask another program for its selection, so copy it and put the clipboard back.
        // Everything here is tuned to be quick: the reader should appear the moment the hotkey is pressed.
        static string CopySelection()
        {
            string before = Native.ReadClipboardText();
            uint stamp = Native.GetClipboardSequenceNumber();

            // The hotkey's own keys are still held down. Lift Alt and W while Ctrl stays down
            // (Ctrl held means the lifted Alt does not open a menu), then press C: the program sees a plain Ctrl+C.
            Native.keybd_event((byte)Native.VK_CONTROL, 0, 0, UIntPtr.Zero);
            Native.keybd_event((byte)Native.VK_MENU, 0, Native.KEYUP, UIntPtr.Zero);
            Native.keybd_event((byte)Native.VK_W, 0, Native.KEYUP, UIntPtr.Zero);
            Native.keybd_event((byte)Native.VK_C, 0, 0, UIntPtr.Zero);
            Native.keybd_event((byte)Native.VK_C, 0, Native.KEYUP, UIntPtr.Zero);
            Native.keybd_event((byte)Native.VK_CONTROL, 0, Native.KEYUP, UIntPtr.Zero);

            // Wait only until the clipboard actually changes, at most 0.7 s.
            Stopwatch wait = Stopwatch.StartNew();
            while (Native.GetClipboardSequenceNumber() == stamp && wait.ElapsedMilliseconds < 700) Thread.Sleep(5);
            if (Native.GetClipboardSequenceNumber() == stamp) return null; // nothing was copied
            string text = Native.ReadClipboardText();

            // Put the old clipboard text back later and off this thread, so it cannot hold up the reader.
            if (before != null && before != text)
            {
                Thread restore = new Thread(delegate ()
                {
                    Thread.Sleep(600);
                    try { Clipboard.SetText(before); } catch (Exception) { }
                });
                restore.SetApartmentState(ApartmentState.STA);
                restore.IsBackground = true;
                restore.Start();
            }
            return text;
        }

        protected override void OnFormClosed(FormClosedEventArgs e)
        {
            Native.UnregisterHotKey(Handle, HotkeyRead);
            ReleaseReadingKeys();
            tray.Visible = false;
            tray.Dispose();
            base.OnFormClosed(e);
        }
    }

    // Start with Windows: keeps a private copy of the exe under %LOCALAPPDATA% and lists it in the
    // current user's Run key, so autostart does not depend on where the exe was first opened from.
    static class Autostart
    {
        const string RunKey = @"Software\Microsoft\Windows\CurrentVersion\Run";
        const string OwnKey = @"Software\ScrollOfWisdomReader";
        const string Name = "ScrollOfWisdomReader";

        public static bool IsOn()
        {
            try { using (RegistryKey k = Registry.CurrentUser.OpenSubKey(RunKey)) return k != null && k.GetValue(Name) != null; }
            catch (Exception) { return false; }
        }

        public static bool SwitchedOff()
        {
            try { using (RegistryKey k = Registry.CurrentUser.OpenSubKey(OwnKey)) return k != null && k.GetValue("AutostartOff") != null; }
            catch (Exception) { return false; }
        }

        public static void Set(bool on)
        {
            try
            {
                using (RegistryKey own = Registry.CurrentUser.CreateSubKey(OwnKey))
                using (RegistryKey run = Registry.CurrentUser.CreateSubKey(RunKey))
                {
                    if (!on)
                    {
                        run.DeleteValue(Name, false);
                        own.SetValue("AutostartOff", 1);
                        return;
                    }
                    own.DeleteValue("AutostartOff", false);
                    string current = Application.ExecutablePath;
                    string folder = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), Name);
                    string target = Path.Combine(folder, Name + ".exe");
                    string start = current;
                    try
                    {
                        if (!string.Equals(current, target, StringComparison.OrdinalIgnoreCase))
                        {
                            Directory.CreateDirectory(folder);
                            File.Copy(current, target, true);
                        }
                        start = target;
                    }
                    catch (Exception) { } // copy failed: start the exe from where it is now
                    run.SetValue(Name, "\"" + start + "\"");
                }
            }
            catch (Exception) { }
        }
    }

    static class Program
    {
        [STAThread]
        static void Main()
        {
            // A newer exe takes over: close every other copy that is still running, whatever its file name.
            int self = Process.GetCurrentProcess().Id;
            foreach (Process p in Process.GetProcesses())
            {
                try
                {
                    if (p.Id != self && p.ProcessName.StartsWith("ScrollOfWisdomReader", StringComparison.OrdinalIgnoreCase))
                    {
                        p.Kill();
                        p.WaitForExit(3000);
                    }
                }
                catch (Exception) { }
            }
            bool first;
            using (Mutex one = new Mutex(true, "ScrollOfWisdomReader.SingleInstance", out first))
            {
                Native.SetProcessDPIAware();
                Words.LoadSpeed();
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                Application.Run(new Host());
            }
        }
    }
}
