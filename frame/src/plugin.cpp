// SPDX-License-Identifier: GPL-3.0-or-later
#include "decoration.h"

#include <KPluginFactory>

K_PLUGIN_FACTORY_WITH_JSON(SkeuopearDecorationFactory, "skeuopear.json", registerPlugin<Skeuopear::Decoration>();)

#include "plugin.moc"
