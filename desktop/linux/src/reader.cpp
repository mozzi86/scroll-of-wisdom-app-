#include "reader.h"

Reader::Reader(QObject *parent) : QObject(parent) {
    m_timer.setSingleShot(true);
    m_timer.setTimerType(Qt::PreciseTimer);
    connect(&m_timer, &QTimer::timeout, this, &Reader::advance);
}

QString Reader::word() const { return m_tokens.isEmpty() ? QString() : m_tokens[m_position].word; }
int Reader::pivot() const { return Words::pivotIndex(word()); }
bool Reader::rightToLeft() const { return Words::isRightToLeft(word()); }

double Reader::progress() const {
    return m_tokens.size() > 1 ? double(m_position) / (m_tokens.size() - 1) : m_tokens.isEmpty() ? 0.0 : 1.0;
}

void Reader::setWordsPerSecond(int value) {
    value = qBound(MinSpeed, value, MaxSpeed);
    if (value == m_wordsPerSecond)
        return;
    m_wordsPerSecond = value;
    emit wordsPerSecondChanged();
}

void Reader::start(const QString &text) {
    m_tokens = Words::tokenize(text);
    m_paused = false;
    if (m_tokens.isEmpty()) {
        fail("empty");
        return;
    }
    m_problem.clear();
    show(0);
}

void Reader::fail(const QString &problem) {
    m_timer.stop();
    m_tokens.clear();
    m_position = 0;
    m_finished = false;
    m_problem = problem;
    emit changed();
}

void Reader::restart() {
    if (m_tokens.isEmpty())
        return;
    m_paused = false;
    show(0);
}

void Reader::togglePause() { setPaused(!m_paused); }

void Reader::setPaused(bool paused) {
    if (m_tokens.isEmpty() || m_finished || paused == m_paused)
        return;
    m_paused = paused;
    // Continuing gives the current word its full time again, so the reader
    // has it in view before the next one arrives.
    if (m_paused) m_timer.stop();
    else m_timer.start(qRound(Words::delayMs(m_tokens[m_position], m_wordsPerSecond)));
    emit changed();
}

void Reader::nextSentence() {
    if (m_tokens.isEmpty())
        return;
    int i = m_position;
    while (i < m_tokens.size() - 1 && !m_tokens[i].stop)
        ++i;
    show(qMin(i + 1, int(m_tokens.size()) - 1));
}

void Reader::previousSentence() {
    if (m_tokens.isEmpty())
        return;
    // From inside a sentence this goes to its start; from its first word, to
    // the start of the one before.
    int i = m_position - 1;
    while (i > 0 && !m_tokens[i - 1].stop)
        --i;
    show(qMax(0, i));
}

void Reader::show(int position) {
    m_position = position;
    m_finished = false;
    if (m_paused) m_timer.stop();
    else m_timer.start(qRound(Words::delayMs(m_tokens[m_position], m_wordsPerSecond)));
    emit changed();
}

void Reader::advance() {
    if (m_position >= m_tokens.size() - 1) {
        m_finished = true;
        emit changed();
        return;
    }
    show(m_position + 1);
}
