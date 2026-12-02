#pragma once

#include <QList>
#include <QString>

// One word of the text, with what follows it, which decides how long it stays.
struct Token {
    QString word;
    bool stop = false;   // ends a sentence
    bool soft = false;   // ends in a comma-like mark
    bool block = false;  // ends a paragraph
};

// The reading rules shared with the Scroll of Wisdom readers on the other
// platforms, so a text feels the same everywhere.
namespace Words {
QList<Token> tokenize(const QString &text);
double delayMs(const Token &token, int wordsPerSecond);
bool isVowel(QChar c);
// Index of the letter the eye should rest on: a little left of the middle.
int pivotIndex(const QString &word);
bool isRightToLeft(const QString &word);
}
