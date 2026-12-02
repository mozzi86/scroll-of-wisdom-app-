#include "placement.h"

QPoint placePopup(const QPoint &pointer, const QRect &screen, const QSize &size, int gap) {
    const int right = screen.x() + screen.width(), bottom = screen.y() + screen.height();
    int x = pointer.x() + gap, y = pointer.y() + gap + 4;
    if (x + size.width() > right) x = pointer.x() - gap - size.width();
    if (y + size.height() > bottom) y = pointer.y() - gap - size.height();
    if (x + size.width() > right) x = right - size.width();
    if (y + size.height() > bottom) y = bottom - size.height();
    if (x < screen.x()) x = screen.x();
    if (y < screen.y()) y = screen.y();
    return {x, y};
}
