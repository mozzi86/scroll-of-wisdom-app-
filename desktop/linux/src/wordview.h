#pragma once

#include <QColor>
#include <QQuickPaintedItem>

// Paints one word lined up on its focus letter, between two tick marks, with
// the progress bar underneath. A painted item, because each letter is placed
// and colored on its own, which a Text item cannot line up on a fixed point.
class WordView : public QQuickPaintedItem {
    Q_OBJECT
    Q_PROPERTY(QString word MEMBER m_word NOTIFY changed)
    Q_PROPERTY(int pivot MEMBER m_pivot NOTIFY changed)
    Q_PROPERTY(bool rightToLeft MEMBER m_rightToLeft NOTIFY changed)
    Q_PROPERTY(double progress MEMBER m_progress NOTIFY changed)
    Q_PROPERTY(bool finished MEMBER m_finished NOTIFY changed)
    Q_PROPERTY(QColor consonantColor MEMBER m_consonant NOTIFY changed)
    Q_PROPERTY(QColor vowelColor MEMBER m_vowel NOTIFY changed)
    Q_PROPERTY(QColor pivotColor MEMBER m_pivotColor NOTIFY changed)
    Q_PROPERTY(QColor lineColor MEMBER m_line NOTIFY changed)

public:
    explicit WordView(QQuickItem *parent = nullptr);
    void paint(QPainter *painter) override;

signals:
    void changed();

private:
    QString m_word;
    int m_pivot = 0;
    bool m_rightToLeft = false;
    double m_progress = 0;
    bool m_finished = false;
    QColor m_consonant{"#e6ebf5"}, m_vowel{"#6cc4ff"}, m_pivotColor{"#ffb454"}, m_line{"#3a3a3c"};
};
