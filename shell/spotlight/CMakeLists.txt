# SPDX-License-Identifier: GPL-3.0-or-later
cmake_minimum_required(VERSION 3.20)
project(skeuopear-search LANGUAGES CXX)

find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 6.6 REQUIRED COMPONENTS Core Gui Widgets DBus)
find_package(KF6 6.0 REQUIRED COMPONENTS Runner GlobalAccel KIO Service CoreAddons Config)
find_package(LayerShellQt 6.0 REQUIRED)

add_executable(skeuopear-search
    src/main.cpp
    src/searchwindow.cpp
    src/searchwindow.h)

target_link_libraries(skeuopear-search PRIVATE
    Qt6::Widgets Qt6::DBus
    KF6::Runner KF6::GlobalAccel KF6::KIOCore KF6::KIOGui KF6::Service KF6::CoreAddons KF6::ConfigCore
    LayerShellQt::Interface)

install(TARGETS skeuopear-search ${KDE_INSTALL_TARGETS_DEFAULT_ARGS})
install(FILES data/skeuopear-search.desktop DESTINATION ${KDE_INSTALL_APPDIR})
