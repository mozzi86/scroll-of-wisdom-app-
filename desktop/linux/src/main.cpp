// wisdom — reads the selected text one word at a time, at the pointer.

#include <QFile>
#include <QGuiApplication>
#include <QIcon>
#include <QLocalServer>
#include <QLocalSocket>
#include <QProcess>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QQuickStyle>
#include <QQuickWindow>
#include <QScreen>
#include <QSettings>
#include <QStandardPaths>
#include <QTextStream>
#include <QUrl>
#include <optional>
#include <unistd.h>

#include <LayerShellQt/Window>

#include "placement.h"
#include "reader.h"
#include "theme.h"
#include "translator.h"
#include "wordview.h"

namespace {

// Wayland keeps what is selected as the primary selection, so it can be read
// directly; nothing is copied and the clipboard stays as it was. No value
// means the tool is missing or hung, which is a different message from an
// empty selection.
std::optional<QString> readSelection() {
    const QString tool = QStandardPaths::findExecutable("wl-paste");
    if (tool.isEmpty())
        return std::nullopt;
    QProcess process;
    process.start(tool, {"--primary", "--no-newline", "--type", "text/plain;charset=utf-8"});
    if (!process.waitForFinished(1500)) {
        process.kill();
        process.waitForFinished(500);
        return std::nullopt;
    }
    // wl-paste exits 1 when nothing is selected, which is simply no text.
    return process.exitCode() == 0 ? QString::fromUtf8(process.readAllStandardOutput()) : QString();
}

// The pointer in the compositor's layout coordinates, from Hyprland. A
// Wayland client is not told where the pointer is until it enters its window.
std::optional<QPoint> pointerPosition() {
    const QString tool = QStandardPaths::findExecutable("hyprctl");
    if (tool.isEmpty() || qEnvironmentVariableIsEmpty("HYPRLAND_INSTANCE_SIGNATURE"))
        return std::nullopt;
    QProcess process;
    process.start(tool, {"cursorpos"});
    if (!process.waitForFinished(500) || process.exitCode() != 0)
        return std::nullopt;
    const auto parts = QString::fromUtf8(process.readAllStandardOutput()).trimmed().split(',');
    bool okX = false, okY = false;
    const QPoint point(parts.value(0).trimmed().toInt(&okX), parts.value(1).trimmed().toInt(&okY));
    return okX && okY ? std::optional<QPoint>(point) : std::nullopt;
}

// Puts the popup beside the pointer, or in the middle of the active screen
// when the pointer position is not known.
void place(QQuickWindow *window) {
    auto *layer = LayerShellQt::Window::get(window);
    const auto pointer = pointerPosition();
    QScreen *screen = pointer ? QGuiApplication::screenAt(*pointer) : nullptr;
    if (!pointer || !screen) {
        layer->setAnchors(LayerShellQt::Window::AnchorNone);
        layer->setWantsToBeOnActiveScreen(true);
        return;
    }
    const QRect area = screen->geometry();
    const QPoint corner = placePopup(*pointer, area, window->size());
    layer->setScreen(screen);
    layer->setAnchors(LayerShellQt::Window::Anchors(LayerShellQt::Window::AnchorTop | LayerShellQt::Window::AnchorLeft));
    layer->setMargins(QMargins(corner.x() - area.x(), corner.y() - area.y(), 0, 0));
}

}

int main(int argc, char *argv[]) {
    // The popup has rounded corners on a transparent surface.
    QQuickWindow::setDefaultAlphaBuffer(true);

    QGuiApplication app(argc, argv);
    app.setApplicationName("wisdom");
    app.setApplicationVersion("0.1.0");
    app.setDesktopFileName("wisdom");
    app.setWindowIcon(QIcon::fromTheme("wisdom"));

    // The text comes from the selection, from the arguments, or from standard
    // input with "-", so a script can hand over any text.
    const QStringList arguments = app.arguments().mid(1);
    QTextStream out(stdout);
    if (arguments.contains("--help") || arguments.contains("-h")) {
        out << "Usage: wisdom            read the selected text\n"
               "       wisdom TEXT...    read the given text\n"
               "       wisdom -          read text from standard input\n";
        return 0;
    }
    if (arguments.contains("--version")) {
        out << "wisdom " << app.applicationVersion() << "\n";
        return 0;
    }
    std::optional<QString> text;
    if (arguments == QStringList{"-"}) {
        QFile input;
        if (input.open(stdin, QIODevice::ReadOnly))
            text = QString::fromUtf8(input.readAll());
    } else if (!arguments.isEmpty()) {
        text = arguments.join(' ');
    } else {
        text = readSelection();
    }

    // Pressing the shortcut again hands the new selection to the popup that
    // is already up, instead of stacking a second one on top of it.
    const QString serverName = QString("wisdom-%1").arg(getuid());
    QLocalSocket running;
    running.connectToServer(serverName);
    if (running.waitForConnected(200)) {
        running.write(text ? text->toUtf8() : QByteArray());
        running.flush();
        running.waitForBytesWritten(500);
        running.disconnectFromServer();
        return 0;
    }

    QQuickStyle::setStyle("Material");
    qmlRegisterType<WordView>("Wisdom", 1, 0, "WordView");

    Translator translator;
    app.installTranslator(&translator);

    Theme theme;
    Reader reader;

    // The speed chosen with the arrow keys is kept for the next text.
    QSettings settings("wisdom", "wisdom");
    reader.setWordsPerSecond(settings.value("wordsPerSecond", Reader::DefaultSpeed).toInt());
    QObject::connect(&reader, &Reader::wordsPerSecondChanged, &app,
                     [&] { settings.setValue("wordsPerSecond", reader.wordsPerSecond()); });

    QQmlApplicationEngine engine;
    QObject::connect(&translator, &Translator::changed, &engine, &QQmlEngine::retranslate);
    engine.rootContext()->setContextProperty("translator", &translator);
    engine.rootContext()->setContextProperty("theme", &theme);
    engine.rootContext()->setContextProperty("reader", &reader);
    engine.load(QUrl("qrc:/Main.qml"));
    if (engine.rootObjects().isEmpty())
        return 1;
    auto *window = qobject_cast<QQuickWindow *>(engine.rootObjects().constFirst());
    if (!window)
        return 1;

    // An overlay layer surface: above every window, placed by margins from the
    // screen's corner, and holding the keyboard while it is up so Escape works
    // whichever window was focused. Focus goes back there when it closes.
    auto *layer = LayerShellQt::Window::get(window);
    layer->setScope("wisdom");
    layer->setLayer(LayerShellQt::Window::LayerOverlay);
    layer->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityExclusive);
    // Margins count from the real screen corner, not from below the bar.
    layer->setExclusiveZone(-1);
    place(window);

    auto begin = [&reader](const std::optional<QString> &value) {
        if (value) reader.start(*value);
        else reader.fail("tool");
    };

    QLocalServer::removeServer(serverName);
    QLocalServer server;
    server.listen(serverName);
    QObject::connect(&server, &QLocalServer::newConnection, &app, [&] {
        QLocalSocket *socket = server.nextPendingConnection();
        QObject::connect(socket, &QLocalSocket::disconnected, &app, [&, socket] {
            const QString received = QString::fromUtf8(socket->readAll());
            socket->deleteLater();
            place(window);
            reader.start(received);
        });
    });

    begin(text);
    window->show();
    return app.exec();
}
