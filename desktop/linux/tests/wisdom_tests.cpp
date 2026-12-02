#include <QDir>
#include <QFile>
#include <QTemporaryDir>
#include <QtTest>

#include "placement.h"
#include "reader.h"
#include "theme.h"
#include "translator.h"
#include "words.h"

class WisdomTests : public QObject {
    Q_OBJECT

private slots:
    void tokenizeMarksSentencesAndParagraphs()
    {
        const auto tokens = Words::tokenize("One, two. Three\nFour \"five.\" six");
        QCOMPARE(tokens.size(), 6);
        QVERIFY(tokens[0].soft && !tokens[0].stop);
        QVERIFY(tokens[1].stop && !tokens[1].block);
        QVERIFY(tokens[2].stop && tokens[2].block);   // the end of a paragraph
        QVERIFY(!tokens[3].stop);
        QVERIFY(tokens[4].stop);                      // the full stop inside the quote
        QVERIFY(tokens[5].block);
    }

    void tokenizeSkipsEmptyText()
    {
        QVERIFY(Words::tokenize(" \n\t \r\n").isEmpty());
    }

    void delayFollowsSpeedAndPunctuation()
    {
        Token plain{"word"}, soft{"word,", false, true}, stop{"word.", true}, block{"word", true, false, true};
        Token longWord{"extraordinary"};
        QCOMPARE(Words::delayMs(plain, 5), 200.0);
        QCOMPARE(Words::delayMs(plain, 10), 100.0);
        QCOMPARE(Words::delayMs(soft, 5), 280.0);
        QCOMPARE(Words::delayMs(stop, 5), 400.0);
        QCOMPARE(Words::delayMs(block, 5), 520.0);
        QCOMPARE(Words::delayMs(longWord, 5), 230.0);
    }

    void pivotSitsLeftOfTheMiddle()
    {
        QCOMPARE(Words::pivotIndex("a"), 0);
        QCOMPARE(Words::pivotIndex("word"), 1);
        QCOMPARE(Words::pivotIndex("wisdom"), 2);
        QCOMPARE(Words::pivotIndex("understand"), 3);
        QCOMPARE(Words::pivotIndex("(word)"), 2);     // leading marks do not count
        QCOMPARE(Words::pivotIndex("-"), 0);
        QCOMPARE(Words::pivotIndex(""), 0);
    }

    void vowelsAndDirection()
    {
        QVERIFY(Words::isVowel(QChar('e')));
        QVERIFY(Words::isVowel(QChar(0x00FC)));       // ü
        QVERIFY(!Words::isVowel(QChar('t')));
        QVERIFY(Words::isRightToLeft(QStringLiteral("حكمة")));
        QVERIFY(!Words::isRightToLeft("wisdom"));
    }

    void popupStaysBesideThePointerAndOnTheScreen()
    {
        const QRect screen(1920, 0, 1920, 1080);
        const QSize size(440, 104);
        QCOMPARE(placePopup({2000, 100}, screen, size), QPoint(2018, 122));
        // Too close to the right and bottom edges: flipped to the other side.
        QCOMPARE(placePopup({3800, 1060}, screen, size), QPoint(3800 - 18 - 440, 1060 - 18 - 104));
        // A screen narrower than the flip needs keeps the popup inside it.
        QCOMPARE(placePopup({100, 50}, QRect(0, 0, 300, 100), QSize(440, 104)), QPoint(0, 0));
    }

    void readerWalksThroughTheText()
    {
        Reader reader;
        reader.setWordsPerSecond(27);
        reader.start("one two three");
        QCOMPARE(reader.word(), QString("one"));
        QCOMPARE(reader.count(), 3);
        QVERIFY(!reader.finished());
        QTRY_VERIFY_WITH_TIMEOUT(reader.finished(), 2000);
        QCOMPARE(reader.word(), QString("three"));
        QCOMPARE(reader.progress(), 1.0);
    }

    void readerPausesAndRestarts()
    {
        Reader reader;
        reader.setWordsPerSecond(27);
        reader.start("one two three four");
        reader.togglePause();
        QTest::qWait(150);
        QCOMPARE(reader.position(), 0);
        reader.togglePause();
        QTRY_VERIFY_WITH_TIMEOUT(reader.finished(), 2000);
        reader.restart();
        QCOMPARE(reader.position(), 0);
        QVERIFY(!reader.finished());
    }

    void readerJumpsBySentence()
    {
        Reader reader;
        reader.start("One two. Three four. Five");
        reader.togglePause();
        reader.nextSentence();
        QCOMPARE(reader.word(), QString("Three"));
        reader.nextSentence();
        QCOMPARE(reader.word(), QString("Five"));
        reader.nextSentence();
        QCOMPARE(reader.word(), QString("Five"));
        reader.previousSentence();
        QCOMPARE(reader.word(), QString("Three"));
        reader.previousSentence();
        QCOMPARE(reader.word(), QString("One"));
        reader.previousSentence();
        QCOMPARE(reader.word(), QString("One"));
    }

    void readerReportsMissingText()
    {
        Reader reader;
        reader.start("  \n ");
        QCOMPARE(reader.problem(), QString("empty"));
        QCOMPARE(reader.count(), 0);
        reader.start("now there is text");
        QCOMPARE(reader.problem(), QString());
        reader.fail("tool");
        QCOMPARE(reader.problem(), QString("tool"));
    }

    void readerKeepsSpeedInRange()
    {
        Reader reader;
        reader.setWordsPerSecond(500);
        QCOMPARE(reader.wordsPerSecond(), 27);
        reader.setWordsPerSecond(0);
        QCOMPARE(reader.wordsPerSecond(), 1);
        reader.faster();
        QCOMPARE(reader.wordsPerSecond(), 2);
    }

    void themeFallsBack()
    {
        QTemporaryDir dir;
        Theme theme(dir.path());
        QCOMPARE(theme.accent(), QString("#FFD60A"));
        QCOMPARE(theme.accentForeground(), QString("black"));
    }

    void themeReadsAccent()
    {
        QTemporaryDir dir;
        QDir(dir.path()).mkpath("theme");
        write(dir.path() + "/theme/colors.toml", "accent = \"#112233\"\n");
        Theme theme(dir.path());
        QCOMPARE(theme.accent(), QString("#112233"));
        QCOMPARE(theme.accentForeground(), QString("white"));
    }

    void translatorFallsBackToEnglish()
    {
        QTemporaryDir dir;
        Translator translator(dir.path() + "/language", dir.path());
        QCOMPARE(translator.language(), QString("en"));
        QVERIFY(translator.translate("Main", "Paused").isNull());
    }

    void shippedCatalogsCoverEveryString()
    {
        // The strings Main.qml shows; a catalog that misses one would leave
        // English in the middle of a translated popup.
        const QStringList strings{"No text is selected.",
                                  "The selection could not be read. Is wl-clipboard installed?",
                                  "Paused", "%1 words per second", "close", "pause", "again", "speed",
                                  "sentence", "keys"};
        for (const QString code : {"de", "ar"}) {
            QTemporaryDir dir;
            write(dir.path() + "/language", code.toUtf8() + "\n");
            Translator translator(dir.path() + "/language", QString(SOURCE_DIR) + "/src/i18n");
            QCOMPARE(translator.language(), code);
            for (const auto &text : strings)
                QVERIFY2(!translator.translate("Main", text.toUtf8().constData()).isEmpty(),
                         qPrintable(code + ": " + text));
        }
    }

private:
    static void write(const QString &path, const QByteArray &contents)
    {
        QFile file(path);
        QVERIFY(file.open(QIODevice::WriteOnly));
        file.write(contents);
    }
};

QTEST_MAIN(WisdomTests)
#include "wisdom_tests.moc"
