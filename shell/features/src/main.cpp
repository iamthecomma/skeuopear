// Mac Features (FEAT1): Skeuopear's own switches, two columns (pack R2-10 "formato" C). See featureswindow.h.
//   skeuopear-features [--section status|keyboard|scrolling|trackpad|windows|dock|experiments] [--grab out.png]
// --grab: render the window into a PNG after it is shown and quit (tests; the window's contents, no frame).
#include "featureswindow.h"

#include <QApplication>
#include <QCommandLineParser>
#include <QTimer>

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    app.setApplicationName(QStringLiteral("skeuopear-features"));
    app.setOrganizationDomain(QStringLiteral("skeuopear.org"));
    app.setApplicationDisplayName(QStringLiteral("Mac Features"));
    app.setDesktopFileName(QStringLiteral("org.skeuopear.features"));
    app.setWindowIcon(QIcon::fromTheme(QStringLiteral("preferences-system")));

    QCommandLineParser args;
    args.addHelpOption();
    QCommandLineOption section(QStringLiteral("section"), QStringLiteral("open on this section"), QStringLiteral("id"));
    QCommandLineOption grab(QStringLiteral("grab"), QStringLiteral("save the window as a PNG and quit (tests)"), QStringLiteral("png"));
    args.addOption(section);
    args.addOption(grab);
    args.process(app);

    FeaturesWindow w;
    if (args.isSet(section) && !w.showSection(args.value(section))) {
        fprintf(stderr, "skeuopear-features: no section %s (%s)\n", qPrintable(args.value(section)),
                qPrintable(w.sectionIds().join(QLatin1Char(' '))));
        return 2;
    }
    w.show();
    if (args.isSet(grab)) {
        const QString out = args.value(grab);
        QTimer::singleShot(qEnvironmentVariableIsSet("SKEUOPEAR_FEATURES_GRAB_MS") ? qEnvironmentVariableIntValue("SKEUOPEAR_FEATURES_GRAB_MS") : 600, &w, [&w, out] { QCoreApplication::exit(w.grab().save(out) ? 0 : 1); });
    }
    return app.exec();
}
