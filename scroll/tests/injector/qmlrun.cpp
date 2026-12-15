// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// R1F2 test aid: QApplication + QQmlApplicationEngine (as KDE Qt Quick apps start), loads argv[1]
#include <QApplication>
#include <QQmlApplicationEngine>
#include <QQuickStyle>
#include <cstdio>
int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    QQmlApplicationEngine e;
    e.load(QUrl::fromLocalFile(QString::fromLocal8Bit(argv[1])));
    std::fprintf(stderr, "r1f2qml: Qt Quick Controls style = %s\n", qPrintable(QQuickStyle::name()));
    return e.rootObjects().isEmpty() ? 1 : app.exec();
}
