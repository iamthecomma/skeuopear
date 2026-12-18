################# includes #################
include_directories(
  animations
  debug
)

include_directories(common)

################# configuration #################
configure_file(config-skeuopear.h.cmake ${CMAKE_CURRENT_BINARY_DIR}/config-skeuopear.h )

########### next target ###############
set(skeuopear_PART_SRCS
    animations/skeuopearanimation.cpp
    animations/skeuopearanimations.cpp
    animations/skeuopearanimationdata.cpp
    animations/skeuopearbaseengine.cpp
    animations/skeuopearbusyindicatordata.cpp
    animations/skeuopearbusyindicatorengine.cpp
    animations/skeuopeardialdata.cpp
    animations/skeuopeardialengine.cpp
    animations/skeuopearenabledata.cpp
    animations/skeuopeargenericdata.cpp
    animations/skeuopearheaderviewdata.cpp
    animations/skeuopearheaderviewengine.cpp
    animations/skeuopearscrollbardata.cpp
    animations/skeuopearscrollbarengine.cpp
    animations/skeuopearspinboxengine.cpp
    animations/skeuopearspinboxdata.cpp
    animations/skeuopearstackedwidgetdata.cpp
    animations/skeuopearstackedwidgetengine.cpp
    animations/skeuopeartabbarengine.cpp
    animations/skeuopeartabbardata.cpp
    animations/skeuopeartoolboxengine.cpp
    animations/skeuopeartransitiondata.cpp
    animations/skeuopeartransitionwidget.cpp
    animations/skeuopearwidgetstateengine.cpp
    animations/skeuopearwidgetstatedata.cpp
    debug/skeuopearwidgetexplorer.cpp
    skeuopearaddeventfilter.cpp
    skeuopearblurhelper.cpp
    skeuopearframeshadow.cpp
    skeuopearhelper.cpp
    skeuopearmdiwindowshadow.cpp
    skeuopearmnemonics.cpp
    skeuopearpropertynames.cpp
    skeuopearshadowhelper.cpp
    skeuopearsplitterproxy.cpp
    skeuopearstyle.cpp
    skeuopearstyleplugin.cpp
    skeuopeartileset.cpp
    skeuopearwindowmanager.cpp
    common/skeuopearboxshadowrenderer.cpp
    skeuopearface.cpp
    skeuopearopticalsize.cpp
    skeuopeartoolsareamanager.cpp
    skeuopearscroll.cpp
    skeuopearwheelfocus.cpp
    skeuopeartransientscroll.cpp
    skeuopearmackeys.cpp
    ${CMAKE_CURRENT_SOURCE_DIR}/../../scroll/src/skeuoscroll.cpp
)
include_directories(${CMAKE_CURRENT_SOURCE_DIR}/../../scroll/src)

kconfig_add_kcfg_files(skeuopear_PART_SRCS skeuopearstyleconfigdata.kcfgc)


add_library(skeuopear MODULE ${skeuopear_PART_SRCS})

ecm_qt_declare_logging_category(skeuopear
    HEADER
        skeuopear_logging.h
    IDENTIFIER
        SKEUOPEAR
    CATEGORY_NAME
        skeuopear
    DEFAULT_SEVERITY
        Warning
)

target_link_libraries(skeuopear
    Qt6::Core
    Qt6::Gui
    Qt6::Widgets
)

if(HAVE_QTDBUS)
    target_link_libraries(skeuopear
        Qt6::DBus
    )
endif()

if( SKEUOPEAR_HAVE_QTQUICK )
    target_link_libraries(skeuopear 
        Qt6::Quick
        KF6::CoreAddons
    )
endif()

target_link_libraries(skeuopear
    KF6::CoreAddons
    KF6::ConfigCore
    KF6::ConfigGui
    KF6::GuiAddons
    KF6::IconThemes
    KF6::WindowSystem
)

target_link_libraries(skeuopear KF6::ColorScheme)


if(KF6FrameworkIntegration_FOUND)
    target_link_libraries(skeuopear  KF6::Style)
endif()




########### install files ###############
install(TARGETS skeuopear  DESTINATION ${KDE_INSTALL_QTPLUGINDIR}/styles/)
install(FILES skeuopear.kcfg DESTINATION ${KDE_INSTALL_KCFGDIR})

