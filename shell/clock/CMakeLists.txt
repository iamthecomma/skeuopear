# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# org.skeuopear.clock: the top-bar clock + calendar popup (SK3 B "Mês + lista"). Update-safe: a plasmoid package on the
# public Plasma applet API (PlasmoidItem) + our own QML module org.skeuopear.clock.private (Qt D-Bus client of the
# Assistente's org.assistente.Agenda1, docs/DBUS.md in assistente-claude). Nothing of KDE is patched or copied.
cmake_minimum_required(VERSION 3.22)
project(skeuopear-clock LANGUAGES CXX)

find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)
include(ECMQmlModule)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 6.6 REQUIRED COMPONENTS Core Qml DBus)
find_package(KF6 6.0 REQUIRED COMPONENTS Service KIO)

ecm_add_qml_module(skeuopearclockplugin URI "org.skeuopear.clock.private" GENERATE_PLUGIN_SOURCE)
target_sources(skeuopearclockplugin PRIVATE src/agendaclient.cpp src/agendaclient.h)
target_include_directories(skeuopearclockplugin PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_link_libraries(skeuopearclockplugin PRIVATE Qt6::Qml Qt6::DBus KF6::Service KF6::KIOGui)
ecm_finalize_qml_module(skeuopearclockplugin DESTINATION ${KDE_INSTALL_QMLDIR})

install(DIRECTORY package/ DESTINATION ${KDE_INSTALL_DATADIR}/plasma/plasmoids/org.skeuopear.clock)
