#include "wordview.h"

#include <QFontMetricsF>
#include <QPainter>

#include "words.h"

WordView::WordView(QQuickItem *parent) : QQuickPaintedItem(parent) {
    setAntialiasing(true);
    connect(this, &WordView::changed, this, [this] { update(); });
}

void WordView::paint(QPainter *painter) {
    const double w = width(), h = height(), pad = 12, tick = 10;
    // The focus point sits left of the middle: most of a word lies to the
    // right of the letter the eye rests on.
    const double pivotX = qRound(w * 0.38);

    painter->setPen(Qt::NoPen);
    painter->setBrush(m_line);
    painter->drawRect(QRectF(pivotX - 1, pad, 2, tick));
    painter->drawRect(QRectF(pivotX - 1, h - pad - tick, 2, tick));
    painter->setBrush(m_finished ? m_pivotColor : m_vowel);
    painter->drawRect(QRectF(pad, h - 6, (w - 2 * pad) * qBound(0.0, m_progress, 1.0), 2));

    if (m_word.isEmpty())
        return;
    const int pivot = qBound(0, m_pivot, int(m_word.size()) - 1);

    // Long words shrink until they fit, rather than running out of the box.
    static const int sizes[] = {36, 32, 28, 24, 20, 17, 15, 12};
    const int last = int(std::size(sizes)) - 1;
    for (int s = 0; s <= last; ++s) {
        QFont font = painter->font();
        font.setPixelSize(sizes[s]);
        font.setBold(true);
        const QFontMetricsF metrics(font);
        const double total = metrics.horizontalAdvance(m_word);
        double x;
        if (m_rightToLeft) {
            // Joined scripts cannot be split at a letter; center the whole word.
            x = (w - total) / 2;
        } else {
            const double before = metrics.horizontalAdvance(m_word.left(pivot));
            const double through = metrics.horizontalAdvance(m_word.left(pivot + 1));
            x = pivotX - (before + through) / 2;
        }
        const bool fits = x >= pad && x + total <= w - pad;
        if (!fits && s < last)
            continue;
        if (!fits)
            x = qMax(pad, qMin(x, w - pad - total));

        painter->setFont(font);
        const double baseline = (h - metrics.height()) / 2 + metrics.ascent() - 1;
        if (m_rightToLeft) {
            painter->setPen(m_consonant);
            painter->drawText(QPointF(x, baseline), m_word);
        } else {
            for (int i = 0; i < m_word.size(); ++i) {
                painter->setPen(i == pivot ? m_pivotColor : Words::isVowel(m_word[i]) ? m_vowel : m_consonant);
                painter->drawText(QPointF(x + metrics.horizontalAdvance(m_word.left(i)), baseline), m_word.mid(i, 1));
            }
        }
        return;
    }
}
