QT += core gui qml quick quickcontrols2 network

CONFIG += c++17 release
TARGET = wisdom
TEMPLATE = app

# The popup is a layer-shell surface, so it can sit at the pointer and take
# Escape without becoming a tiled window.
INCLUDEPATH += /usr/include/LayerShellQt
LIBS += -lLayerShellQtInterface

HEADERS += \
    src/words.h \
    src/placement.h \
    src/reader.h \
    src/wordview.h \
    src/theme.h \
    src/translator.h

SOURCES += \
    src/main.cpp \
    src/words.cpp \
    src/placement.cpp \
    src/reader.cpp \
    src/wordview.cpp \
    src/theme.cpp \
    src/translator.cpp

RESOURCES += src/resources.qrc
