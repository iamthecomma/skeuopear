# SPDX-License-Identifier: GPL-3.0-or-later
cmake_minimum_required(VERSION 3.22)
project(skeuopear-delete VERSION 0.1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)

find_package(Qt6 6.5 REQUIRED COMPONENTS Core DBus Widgets)
find_package(KF6 6.0 REQUIRED COMPONENTS KIO Notifications I18n WidgetsAddons)

add_executable(skeuopear-delete src/main.cpp src/daemon.cpp src/daemon.h)
target_compile_definitions(skeuopear-delete PRIVATE TRANSLATION_DOMAIN="skeuopear-delete")
target_link_libraries(skeuopear-delete PRIVATE
    Qt6::Core Qt6::DBus Qt6::Widgets KF6::WidgetsAddons
    KF6::KIOCore KF6::KIOGui KF6::Notifications KF6::I18n)

install(TARGETS skeuopear-delete ${KDE_INSTALL_TARGETS_DEFAULT_ARGS})
install(FILES data/org.skeuopear.Delete.service DESTINATION ${KDE_INSTALL_DBUSSERVICEDIR})
install(FILES data/skeuopear-delete.service DESTINATION ${KDE_INSTALL_SYSTEMDUSERUNITDIR})
install(FILES data/skeuopear-delete.desktop DESTINATION ${KDE_INSTALL_DATADIR}/kio/servicemenus)
install(FILES data/skeuopear-delete.notifyrc DESTINATION ${KDE_INSTALL_KNOTIFYRCDIR})
install(FILES data/skeuopear-trash-sound.service DESTINATION ${KDE_INSTALL_SYSTEMDUSERUNITDIR})
install(FILES data/sounds/trash.wav DESTINATION ${KDE_INSTALL_SOUNDDIR}/skeuopear)
