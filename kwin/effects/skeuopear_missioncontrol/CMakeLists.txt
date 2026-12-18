# Skeuopear Mission Control follows the fingers: C++ KWin effect (internal KWin API: rebuilt for every KWin release; see README.md)
cmake_minimum_required(VERSION 3.22)
project(skeuopear_missioncontrol LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
find_package(ECM 6.0 REQUIRED NO_MODULE)
list(APPEND CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
include(KDEInstallDirs)
include(KDECMakeSettings)
find_package(Qt6 REQUIRED COMPONENTS Core Gui DBus Quick Widgets)
find_package(KF6 REQUIRED COMPONENTS CoreAddons Config)
find_package(KF6 REQUIRED COMPONENTS WindowSystem)
find_package(Vulkan)  # KWin::kwin links Vulkan::Vulkan
find_package(KWin REQUIRED)

# The KWin version this build is for; the plugin refuses to load in any other (KWin itself also refuses a plugin whose
# IID names another plugin version). Test options prove both refusals without a second KWin.
set(SKEUOPEAR_KWIN_VERSION "${KWin_VERSION}" CACHE STRING "KWin version the plugin may load in")
option(SKEUOPEAR_TEST_FAKE_IID "test only: build with another KWin plugin IID" OFF)
message(STATUS "skeuopear_missioncontrol: for KWin ${SKEUOPEAR_KWIN_VERSION} (found ${KWin_VERSION})")

kcoreaddons_add_plugin(skeuopear_missioncontrol SOURCES missioncontrol.cpp INSTALL_NAMESPACE "kwin/effects/plugins")
set_target_properties(skeuopear_missioncontrol PROPERTIES AUTOMOC ON)
target_compile_definitions(skeuopear_missioncontrol PRIVATE SKEUOPEAR_KWIN_VERSION="${SKEUOPEAR_KWIN_VERSION}")
if(SKEUOPEAR_TEST_FAKE_IID)
    target_compile_definitions(skeuopear_missioncontrol PRIVATE SKEUOPEAR_TEST_FAKE_IID=1)
endif()
target_include_directories(skeuopear_missioncontrol PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/../common)
target_link_libraries(skeuopear_missioncontrol PRIVATE KWin::kwin Qt6::Core Qt6::Gui Qt6::DBus KF6::CoreAddons KF6::ConfigCore)
