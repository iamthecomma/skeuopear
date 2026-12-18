# macdock — the standalone Dock (fedora-mac-desktop, MOD-REGISTRY §6). Level 2: our own program on public APIs only
# (Qt, KF6 frameworks, layer-shell-qt, KWin's versioned Wayland protocols), so a Plasma update needs no rebuild.
cmake_minimum_required(VERSION 3.20)
# GuiPrivate is used for ONE call: the Dock surface's wl_surface (QPlatformNativeInterface, unchanged since Qt 5), which
# KWin needs as the minimise target of each window (Genie flies into the icon). Everything else is public API.
set(QT_NO_PRIVATE_MODULE_WARNING ON)
project(macdock VERSION 0.3.0 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 6.8 REQUIRED COMPONENTS Core Gui GuiPrivate Widgets Qml Quick WaylandClient DBus)
find_package(ECM 6.0 REQUIRED NO_MODULE)
list(APPEND CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
find_package(KF6KIO 6.0 REQUIRED)
find_package(KF6Service 6.0 REQUIRED)
find_package(KF6Config 6.0 REQUIRED)
find_package(KF6CoreAddons 6.0 REQUIRED)
find_package(KF6GlobalAccel 6.0 REQUIRED)
find_package(LayerShellQt REQUIRED)
find_package(PlasmaWaylandProtocols REQUIRED)
find_package(Wayland REQUIRED COMPONENTS Client)

qt_add_executable(macdock
    src/main.cpp
    src/windowtracker.cpp src/windowtracker.h
    src/appresolver.cpp src/appresolver.h
    src/dockmodel.cpp src/dockmodel.h
    src/dockwindow.cpp src/dockwindow.h
    src/folderwatch.cpp src/folderwatch.h
    src/iconprovider.cpp src/iconprovider.h src/iconsize.cpp src/iconsize.h src/deleteprogress.cpp src/deleteprogress.h
    src/launchpadhost.cpp src/launchpadhost.h
    src/skinoverlay.cpp src/skinoverlay.h
)
qt6_generate_wayland_protocol_client_sources(macdock
    PRIVATE_CODE
    FILES ${PLASMA_WAYLAND_PROTOCOLS_DIR}/plasma-window-management.xml)

qt_add_resources(macdock "qml"
    PREFIX "/"
    FILES
        qml/Main.qml qml/DockItem.qml qml/Light.qml qml/Label.qml qml/TrashIcon.qml qml/StackIcon.qml
        qml/StackPopup.qml qml/Skin.qml
        qml/launchpad/qmldir qml/launchpad/LaunchpadWindow.qml qml/launchpad/LaunchpadState.qml
        qml/launchpad/FolderPanel.qml qml/launchpad/TileArt.qml qml/launchpad/Motion.qml qml/launchpad/layout.js
        qml/launchpad/ContextMenu.qml
        art/trash-empty.svg art/trash-full.svg art/brushed.png

)
target_compile_definitions(macdock PRIVATE MACDOCK_VERSION="${PROJECT_VERSION}")

target_link_libraries(macdock PRIVATE
    Qt6::Core Qt6::Gui Qt6::GuiPrivate Qt6::Widgets Qt6::Qml Qt6::Quick Qt6::WaylandClient Qt6::DBus
    KF6::KIOGui KF6::KIOCore KF6::Service KF6::ConfigCore KF6::CoreAddons KF6::GlobalAccel
    LayerShellQt::Interface Wayland::Client)

install(TARGETS macdock RUNTIME DESTINATION bin)
# the Dock's Launchpad place (and a way for menus/KRunner to open it): a D-Bus call to the running Dock
install(FILES data/org.skeuopear.launchpad.desktop DESTINATION share/applications)
# the Dock's own entry: its app id (main.cpp setDesktopFileName) and KWin's grant of the window-management protocol,
# which KWin gives only to the program at this Exec path
include(GNUInstallDirs)
set(MACDOCK_BIN "${CMAKE_INSTALL_FULL_BINDIR}/macdock")
configure_file(data/org.skeuopear.macdock.desktop.in org.skeuopear.macdock.desktop @ONLY)
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/org.skeuopear.macdock.desktop DESTINATION share/applications)

# "Keep in Dock" everywhere he right-clicks an app (KEEP1, user 2026-12-18); each part only calls the Dock's D-Bus
# (org.skeuopear.macdock /Launchpad keepInDock / isInDock / dockApps / dockAppsChanged):
# - Dolphin and every KIO file view: a KFileItemAction plugin on an app's .desktop file (public KIO API)
include(KDEInstallDirs)
add_library(macdockfileitemaction MODULE fileitemaction/macdockfileitemaction.cpp)
set_target_properties(macdockfileitemaction PROPERTIES PREFIX "")
target_compile_definitions(macdockfileitemaction PRIVATE KPLUGINFACTORY_PLUGIN_CLASS_INTERNAL_NAME=macdockfileitemaction_factory)
target_link_libraries(macdockfileitemaction PRIVATE Qt6::DBus Qt6::Widgets KF6::KIOWidgets KF6::KIOCore
                      KF6::ConfigCore KF6::CoreAddons)
install(TARGETS macdockfileitemaction DESTINATION ${KDE_INSTALL_PLUGINDIR}/kf6/kfileitemaction)
# - the Application Launcher (Kickoff), lists and search results: an invisible applet with the task-manager id kicker
#   looks for (kickoff-bridge/contents/ui/main.qml says why), and the item's words: "Pin to Task Manager" → "Keep in Dock"
#   from a libkicker catalog that plasmashell reads under LANGUAGE=en_US@skeuopear (kickoff-bridge/README.md)
install(DIRECTORY kickoff-bridge/ DESTINATION ${KDE_INSTALL_DATADIR}/plasma/plasmoids/org.kde.plasma.expandingiconstaskmanager
        PATTERN README.md EXCLUDE PATTERN "*.po" EXCLUDE PATTERN "*.conf" EXCLUDE)
find_program(MSGFMT msgfmt REQUIRED)
add_custom_command(OUTPUT ${CMAKE_CURRENT_BINARY_DIR}/libkicker.mo
    COMMAND ${MSGFMT} -o ${CMAKE_CURRENT_BINARY_DIR}/libkicker.mo ${CMAKE_CURRENT_SOURCE_DIR}/kickoff-bridge/libkicker.po
    DEPENDS kickoff-bridge/libkicker.po)
add_custom_target(macdock_kicker_words ALL DEPENDS ${CMAKE_CURRENT_BINARY_DIR}/libkicker.mo)
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/libkicker.mo DESTINATION ${KDE_INSTALL_LOCALEDIR}/en_US@skeuopear/LC_MESSAGES)
install(FILES kickoff-bridge/skeuopear-kicker-words.conf
        DESTINATION ${KDE_INSTALL_SYSTEMDUSERUNITDIR}/plasma-plasmashell.service.d)
