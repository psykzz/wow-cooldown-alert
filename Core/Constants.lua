-- Constants.lua
-- Addon-wide identifiers and default saved-variable values. Loaded first so
-- every other module can rely on these existing.

CooldownAlert = CooldownAlert or {}

CooldownAlert.ADDON_NAME = "CooldownAlert"

-- Default values used for first-time initialization and Settings API defaults.
CooldownAlertDB_Defaults = {
    holdTime    = 0.3,
    fadeOutTime = 0.7,
    showText    = true,
    fontSize    = 28,
    fontFace    = "Fonts\\FRIZQT__.TTF",
    fontFlags   = "OUTLINE",
    textColorR  = 1,
    textColorG  = 1,
    textColorB  = 1,
    textOpacity = 1,
    showIcon    = true,
    iconOpacity = 1,
    iconSize    = 48,
    posX        = 0,
    posY        = 0,
    textFormat  = "auto3",
}
