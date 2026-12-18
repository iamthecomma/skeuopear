# Skeuopear window frame: KDecoration3 plugin driven by frame recipes (JSON).
# SPDX-License-Identifier: GPL-3.0-or-later
cmake_minimum_required(VERSION 3.22)
project(skeuopear-frame VERSION 0.1 LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(QT_MIN_VERSION 6.8)
find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)
set(CMAKE_CXX_STANDARD 20)

find_package(Qt6 ${QT_MIN_VERSION} REQUIRED COMPONENTS Core Gui DBus)
find_package(KF6CoreAddons REQUIRED)
find_package(KF6Config REQUIRED)
find_package(KDecoration3 REQUIRED)

add_library(org.kde.skeuopear MODULE
    src/plugin.cpp
    src/recipe.cpp
    src/paint.cpp
    src/decoration.cpp
    src/button.cpp)
target_link_libraries(org.kde.skeuopear PRIVATE Qt6::Core Qt6::Gui Qt6::DBus KF6::CoreAddons KF6::ConfigCore KDecoration3::KDecoration)
target_compile_definitions(org.kde.skeuopear PRIVATE QT_NO_KEYWORDS)

# recipes: <prefix>/share/skeuopear/frame/recipes/*.json
install(TARGETS org.kde.skeuopear DESTINATION ${KDE_INSTALL_PLUGINDIR}/org.kde.kdecoration3)
install(DIRECTORY recipes/ DESTINATION ${KDE_INSTALL_DATADIR}/skeuopear/frame/recipes FILES_MATCHING PATTERN "*.json")
