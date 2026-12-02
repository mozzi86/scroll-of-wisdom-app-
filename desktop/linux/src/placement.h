#pragma once

#include <QPoint>
#include <QRect>
#include <QSize>

// Where the popup goes: just below and right of the pointer, flipped to the
// other side where it would leave the screen, and never outside it.
QPoint placePopup(const QPoint &pointer, const QRect &screen, const QSize &size, int gap = 18);
