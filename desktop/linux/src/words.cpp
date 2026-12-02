#include "words.h"

#include <QRegularExpression>

namespace {
bool endsWithAny(const QString &word, const QString &marks) {
    return !word.isEmpty() && marks.contains(word.back());
}
}

QList<Token> Words::tokenize(const QString &text) {
    QList<Token> tokens;
    static const QRegularExpression lineBreak("[\\r\\n]+");
    static const QRegularExpression space(QStringLiteral("[ \\t\u00A0]+"));
    static const QString closers = QStringLiteral("\"')]»“”’");
    const auto paragraphs = text.split(lineBreak, Qt::SkipEmptyParts);
    for (const auto &paragraph : paragraphs) {
        const auto words = paragraph.split(space, Qt::SkipEmptyParts);
        for (int i = 0; i < words.size(); ++i) {
            const QString &word = words[i];
            const bool last = i == words.size() - 1;
            // A closing quote or bracket after the full stop still ends the sentence.
            QString bare = word;
            while (!bare.isEmpty() && closers.contains(bare.back()))
                bare.chop(1);
            Token token;
            token.word = word;
            token.block = last;
            token.stop = last || endsWithAny(bare, QStringLiteral(".!?؟…"));
            token.soft = endsWithAny(word, QStringLiteral(",;:،؛"));
            tokens.append(token);
        }
    }
    return tokens;
}

double Words::delayMs(const Token &token, int wordsPerSecond) {
    double delay = 1000.0 / qMax(1, wordsPerSecond);
    if (token.block) delay *= 2.6;
    else if (token.stop) delay *= 2.0;
    else if (token.soft) delay *= 1.4;
    if (token.word.size() > 9) delay *= 1.15;
    return delay;
}

bool Words::isVowel(QChar c) {
    static const QString vowels = QStringLiteral("aeiouyäöüàáâãåæèéêëìíîïòóôõøœùúûýÿAEIOUYÄÖÜ");
    return vowels.contains(c);
}

int Words::pivotIndex(const QString &word) {
    if (word.isEmpty())
        return 0;
    int letters = 0, lead = 0;
    bool seen = false;
    for (const QChar c : word) {
        if (c.isLetterOrNumber()) { ++letters; seen = true; }
        else if (!seen) ++lead;
    }
    const int offset = letters <= 1 ? 0 : letters <= 5 ? 1 : letters <= 9 ? 2 : letters <= 13 ? 3 : 4;
    return qMin(int(word.size()) - 1, lead + offset);
}

bool Words::isRightToLeft(const QString &word) {
    for (const QChar c : word)
        if (c.unicode() >= 0x0590 && c.unicode() <= 0x08FF)
            return true;
    return false;
}
