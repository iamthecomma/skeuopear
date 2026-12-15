"""Short labels stamped on the KDE file-type drawings (tools/build.py): the extension people know, at most 4 characters.

Rules are (substring of the icon name, label), checked in order: the first match wins, so specific ones come first.
Names no rule catches fall back to build._label (the last word of the name). Written 2026-11-25 (session P2) after the
automatic labels came out as "12", "SHOR", "POIN" …
"""
from __future__ import annotations

RULES = [
    # launcher
    ("x-desktop", "APP"), ("ms-shortcut", "LNK"), ("kexiproject-shortcut", "KEXI"),
    # ebook
    ("comicbook+zip", "CBZ"), ("comicbook-rar", "CBR"), ("dvi", "DVI"), ("fictionbook", "FB2"), ("fb2", "FB2"),
    ("mobipocket", "MOBI"), ("mobi8", "AZW3"), ("audiobook", "M4B"), ("winhlp", "HLP"), ("ebook-reader", "BOOK"),
    ("djvu", "DJVU"), ("x-cb7", "CB7"), ("x-cbt", "CBT"),
    # certificate
    ("pgp-encrypted", "GPG"), ("multipart-encrypted", "MIME"), ("multipart-signed", "MIME"), ("encrypted", "GPG"),
    ("pgp-keys", "KEY"), ("pgp-signature", "SIG"), ("pkcs7-signature", "P7S"), ("pkcs10", "CSR"), ("pkcs12", "P12"),
    ("pkcs7-mime", "P7M"), ("pkcs7-cert", "P7B"), ("pkcs8", "P8"), ("pkix-crl", "CRL"), ("cerl", "CRL"), ("crl", "CRL"), ("pkipath", "PKI"),
    ("keygroup", "KEYS"), ("pem-key", "PEM"), ("kwallet", "KWL"), ("java-keystore", "JKS"), ("pgp", "PGP"), ("cert", "CRT"),
    # email
    ("msoutlook", "MSG"), ("stardivision.mail", "SDM"), ("message-rfc822", "EML"), ("message-news", "NEWS"),
    ("message-partial", "PART"), ("rmail", "MAIL"), ("distribution-list", "LIST"), ("tnef", "TNEF"), ("multipart-", "MIME"),
    ("x-icq", "ICQ"), ("message", "EML"),
    # feed
    ("podcast", "POD"), ("atom+xml", "ATOM"), ("rss", "RSS"), ("opml", "OPML"),
    # spreadsheet
    ("excel.addin", "XLAM"), ("sheet.binary", "XLSB"), ("excel.sheet.macro", "XLSM"), ("excel.template", "XLTM"),
    ("spreadsheetml.sheet", "XLSX"), ("ms-excel", "XLS"), ("stardivision.calc", "SDC"), ("calc.template", "STC"),
    ("sun.xml.calc", "SXC"), ("spreadsheet-template", "OTS"), ("applixspreadsheet", "AS"), ("gnumeric", "GNM"),
    ("quattropro", "QPW"), ("text-csv", "CSV"), ("text-spreadsheet", "TSV"), ("opendocument.chart", "ODC"),
    ("spreadsheet", "ODS"),
    # presentation
    ("powerpoint.addin", "PPAM"), ("powerpoint.presentation.macro", "PPTM"), ("powerpoint.slide.macro", "SLDM"),
    ("powerpoint.slideshow", "PPSM"), ("powerpoint.template", "POTM"), ("presentationml.slideshow", "PPSX"),
    ("presentationml.presentation", "PPTX"), ("ms-powerpoint", "PPT"), ("impress.template", "STI"), ("sun.xml.impress", "SXI"),
    ("presentation-template", "OTP"), ("kpresenter", "KPR"), ("presentation", "ODP"),
    # drawing
    ("draw.template", "OTG"), ("drawing.template", "OTG"), ("drawing-template", "OTG"), ("graphics-template", "OTG"),
    ("opendocument.graphics", "ODG"), ("opendocument.image", "ODI"), ("illustrator", "AI"), ("ms-publisher", "PUB"),
    ("scribus", "SLA"), ("stardivision.draw", "SDA"), ("stardivision.math", "SMF"), ("sun.xml.draw", "SXD"), ("visio", "VSD"),
    ("kontour", "KON"), ("tgif", "OBJ"), ("dgn", "DGN"), ("dwg", "DWG"), ("xfig", "FIG"), ("dia-diagram", "DIA"),
    ("model-stl", "STL"), ("drawing", "ODG"),
    # formula
    ("formula-template", "OTF"), ("mathematica", "NB"), ("mathml", "MML"), ("sun.xml.math", "SXM"), ("kformula", "KFO"),
    ("cabri", "FIG"), ("drgeo", "FGEO"), ("kgeo", "KGEO"), ("x-kig", "KIG"), ("kmplot", "FKT"), ("kseg", "SEG"),
    ("formula", "ODF"),
    # database
    ("ms-access", "MDB"), ("kexi-connectiondata", "KEXI"), ("kexiproject-sqlite", "KEXI"), ("sqlite", "DB"), ("rdata", "RDA"),
    ("gdbm", "GDBM"), ("x-root", "ROOT"), ("spss-por", "POR"), ("spss-sav", "SAV"), ("collection.virtual", "VDIR"),
    ("application-sql", "SQL"), ("database", "ODB"),
    # word processing
    ("msonenote", "ONE"), ("msword-template", "DOT"), ("msword", "DOC"), ("x-sxw", "SXW"), ("infopath", "XSN"),
    ("word.document.macro", "DOCM"), ("word.template.macro", "DOTM"), ("wordprocessingml", "DOCX"), ("ms-word", "DOC"),
    ("text-master", "ODM"), ("master-document", "ODM"), ("text-template", "OTT"), ("text-web", "OTH"),
    ("writer.global", "SXG"), ("writer.template", "STW"), ("sun.xml.writer", "SXW"), ("wordperfect", "WPD"),
    ("abiword", "ABW"), ("appliword", "AW"), ("kwordquiz", "KVTM"), ("x-kword", "KWD"), ("x-lyx", "LYX"), ("mswrite", "WRI"),
    ("text-enriched", "ETX"), ("x-hwp", "HWP"), ("x-mif", "MIF"), ("odf", "ODF"), ("opendocument.text", "ODT"),
    ("oasis-text", "ODT"), ("libreoffice-text", "ODT"), ("office-document", "ODT"),
    # packages
    ("app-bundle", "AAB"), ("appimage", "APP"), ("debian", "DEB"), ("flatpak.ref", "REF"), ("flatpak.repo", "REPO"),
    ("flatpak", "FLAT"), ("fontspackage", "FONT"), ("fonts-package", "FONT"), ("openofficeorg.extension", "OXT"),
    ("libreoffice-extension", "OXT"), ("x-kcsrc", "KCS"), ("x-plasma", "PLAS"), ("e-theme", "EDJ"), ("windows-themepack", "THEM"),
    ("ktheme", "KTH"), ("x-theme", "THEM"), ("xpinstall", "XPI"), ("source-rpm", "SRPM"), ("rpm-spec", "SPEC"), ("vnd.palm", "PRC"),
    ("kopete-emoticons", "EMO"), ("x-kns", "KNS"), ("superkaramba", "SKZ"), ("x-msi", "MSI"), ("package-x-generic", "PKG"), ("package-generic", "PKG"),
    # game files
    ("chess-pgn", "PGN"), ("x-kolf", "KOLF"), ("kourse", "CRS"), ("mame-chd", "CHD"), ("tuberling", "TUB"), ("wii-wad", "WAD"),
    ("snes", "SFC"), ("gameboy-color", "GBC"), ("gameboy", "GB"), ("gba-rom", "GBA"), ("n64", "N64"), ("nes-rom", "NES"),
    ("nintendo-ds", "NDS"), ("nintendo-3ds", "3DS"), ("genesis", "MD"), ("gamegear", "GG"), ("sms-rom", "SMS"),
    ("gamecube", "GCM"), ("wii-rom", "WII"), ("dreamcast", "GDI"), ("saturn", "SAT"), ("sega-cd", "SCD"), ("pc-engine", "PCE"),
    ("neo-geo", "NGP"), ("wonderswan-color", "WSC"), ("wonderswan", "WS"), ("virtual-boy", "VB"), ("sg1000", "SG"),
    ("sega-pico", "PICO"), ("msrom", "MSX"), ("rom", "ROM"),
    # subtitles
    ("srtrip", "SRT"), ("subrip", "SRT"), ("microdvd", "SUB"), ("mpsub", "SUB"), ("subviewer", "SUB"),
    # downloads
    ("bittorrent", "TORR"), ("kgetlist", "KGET"), ("partial-download", "PART"), ("gnunet", "GNUN"), ("metalink", "META"),
    # source code
    ("ipynb", "IPYN"), ("geo+json", "JSON"), ("ld+json", "JSON"), ("coffeescript", "COFF"), ("class-file", "CLAS"),
    ("x-designer", "UI"), ("gdscript", "GD"), ("gettext-translation", "PO"), ("godot-project", "GODO"),
    ("godot-resource", "TRES"), ("godot-scene", "TSCN"), ("godot-shader", "GDSH"), ("x-glade", "UI"), ("troff-man", "MAN"),
    ("c++hdr", "HPP"), ("c++src", "CPP"), ("chdr", "H"), ("csrc", "C"), ("objchdr", "H"), ("objcsrc", "M"), ("csharp", "CS"),
    ("javascript", "JS"), ("java-source", "JAVA"), ("common-lisp", "LISP"), ("adasrc", "ADA"), ("python", "PY"),
    ("haskell", "HS"), ("kotlin", "KT"), ("makefile", "MAKE"), ("cmake", "CMAK"), ("lilypond", "LY"), ("katefilelist", "KATE"),
    ("trolltech.linguist", "TS"), ("typst", "TYP"), ("x-ruby", "RB"), ("x-perl", "PL"), ("text-rust", "RS"), ("text-go", "GO"),
    ("crystal", "CR"), ("pascal", "PAS"), ("scala", "SCA"), ("dockerfile", "DOCK"), ("x-copying", "TXT"), ("x-credits", "TXT"),
    ("x-readme", "TXT"), ("bps-patch", "BPS"), ("ips-patch", "IPS"), ("bsdiff", "DIFF"), ("text-x-patch", "DIFF"),
    ("kommander", "KMDR"), ("quanta", "QNT"), ("text-x-hex", "HEX"), ("xliff", "XLF"), ("rdf", "RDF"), ("owl+xml", "OWL"),
    ("relaxng", "RNG"), ("xslt", "XSLT"), ("xslfo", "FO"), ("text-x-dtd", "DTD"), ("sgml", "SGML"), ("troff", "ROFF"),
    ("vnd.abc", "ABC"), ("x-sass", "SASS"), ("x-scss", "SCSS"), ("x-cobol", "COB"), ("x-nim", "NIM"), ("x-qml", "QML"),
    ("text-x-r", "R"), ("x-lua", "LUA"), ("x-tcl", "TCL"), ("text-x-po", "PO"), ("kvtml", "KVTM"), ("x-turtle", "TTL"),
    ("x-uml", "UML"), ("x-asp", "ASP"), ("x-awk", "AWK"), ("x-m4", "M4"), ("x-php", "PHP"), ("x-java", "JAVA"),
    ("text-java", "JAVA"), ("cbor", "CBOR"), ("toml", "TOML"), ("wasm", "WASM"), ("yaml", "YAML"), ("x-xsd", "XSD"),
    ("application-xsd", "XSD"), ("text-css", "CSS"), ("x-rust", "RS"),
    # documents of particular apps
    ("dicom", "DCM"), ("mpegurl", "M3U8"), ("pkpass", "PASS"), ("kml", "KML"), ("kmz", "KMZ"), ("iccprofile", "ICC"),
    ("bluedevil-sendfile", "SEND"), ("kphotoalbum", "KPA"), ("qt.resource", "QRC"), ("audacity", "AUP"), ("blender", "BLND"),
    ("cisco-vpn", "PCF"), ("egon", "EGN"), ("x-k3b", "K3B"), ("kdenlivetitle", "KDET"), ("kdenlive", "KDEN"),
    ("kmymoney", "KMY"), ("kplato.work", "PLW"), ("plan.work", "PLW"), ("kplato", "PLAN"), ("kde.plan", "PLAN"),
    ("labplot", "LML"), ("marble", "KML"), ("openvpn", "OVPN"), ("qet-element", "ELMT"), ("qet-project", "QET"),
    ("x-sif", "SIF"), ("skgc", "SKGC"), ("x-skg", "SKG"), ("xmind", "XMND"), ("gml+xml", "GML"), ("gpx", "GPX"), ("pcap", "PCAP"),
    ("kcachegrind", "PROF"), ("ksysguard", "SGRD"), ("kugar", "KUD"),
    # special files
    ("blockdevice", "BLK"), ("chardevice", "CHR"), ("inode-fifo", "FIFO"), ("mount-point", "MNT"), ("inode-socket", "SOCK"),
    # disc and media content
    ("audio-cdda", "CD"), ("audio-dvd", "DVD"), ("audio-player", "MP3"), ("blank-bd", "BD"), ("blank-cd", "CD"),
    ("blank-dvd", "DVD"), ("blank-hddvd", "HD"), ("image-dcf", "DCF"), ("picturecd", "PCD"), ("unix-software", "SOFT"),
    ("win32-software", "EXE"), ("content-software", "SOFT"), ("video-bluray", "BD"), ("video-dvd", "DVD"), ("video-hddvd", "HD"),
    ("video-svcd", "SVCD"), ("video-vcd", "VCD"),
    # generic endings last
    ("json", "JSON"), ("xml", "XML"), ("sql", "SQL"),
]


def kde_label(name: str) -> str | None:
    for sub, lab in RULES:
        if sub in name:
            return lab
    return None
