QT += core gui quick quickcontrols2 testlib
CONFIG += c++17 testcase
TARGET = wisdom_tests
TEMPLATE = app

INCLUDEPATH += ../src

HEADERS += ../src/words.h ../src/placement.h ../src/reader.h ../src/theme.h ../src/translator.h
SOURCES += wisdom_tests.cpp ../src/words.cpp ../src/placement.cpp ../src/reader.cpp ../src/theme.cpp ../src/translator.cpp
DEFINES += SOURCE_DIR=\\\"$$PWD/..\\\"
