#pragma once

#include <QList>
#include <QObject>
#include <QTimer>

#include "words.h"

// Shows a text one word at a time. QML binds to the current word; the timing
// lives here so it can be tested without a window.
class Reader : public QObject {
    Q_OBJECT
    Q_PROPERTY(QString word READ word NOTIFY changed)
    Q_PROPERTY(int pivot READ pivot NOTIFY changed)
    Q_PROPERTY(bool rightToLeft READ rightToLeft NOTIFY changed)
    Q_PROPERTY(double progress READ progress NOTIFY changed)
    Q_PROPERTY(int count READ count NOTIFY changed)
    Q_PROPERTY(bool finished READ finished NOTIFY changed)
    Q_PROPERTY(bool paused READ paused NOTIFY changed)
    Q_PROPERTY(QString problem READ problem NOTIFY changed)
    Q_PROPERTY(int wordsPerSecond READ wordsPerSecond WRITE setWordsPerSecond NOTIFY wordsPerSecondChanged)

public:
    static constexpr int MinSpeed = 1, MaxSpeed = 27, DefaultSpeed = 5;

    explicit Reader(QObject *parent = nullptr);

    QString word() const;
    int pivot() const;
    bool rightToLeft() const;
    double progress() const;
    int count() const { return m_tokens.size(); }
    int position() const { return m_position; }
    bool finished() const { return m_finished; }
    bool paused() const { return m_paused; }
    // Empty while reading; "empty" when there was no text, "tool" when the
    // selection could not be read at all.
    QString problem() const { return m_problem; }
    int wordsPerSecond() const { return m_wordsPerSecond; }
    void setWordsPerSecond(int value);

    Q_INVOKABLE void start(const QString &text);
    Q_INVOKABLE void fail(const QString &problem);
    Q_INVOKABLE void restart();
    Q_INVOKABLE void togglePause();
    Q_INVOKABLE void setPaused(bool paused);
    Q_INVOKABLE void faster() { setWordsPerSecond(m_wordsPerSecond + 1); }
    Q_INVOKABLE void slower() { setWordsPerSecond(m_wordsPerSecond - 1); }
    Q_INVOKABLE void nextSentence();
    Q_INVOKABLE void previousSentence();

signals:
    void changed();
    void wordsPerSecondChanged();

private:
    void show(int position);
    void advance();

    QList<Token> m_tokens;
    int m_position = 0;
    bool m_finished = false;
    bool m_paused = false;
    QString m_problem;
    int m_wordsPerSecond = DefaultSpeed;
    QTimer m_timer;
};
