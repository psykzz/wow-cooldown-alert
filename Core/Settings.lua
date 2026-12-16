-- Settings.lua
-- Applies persisted CooldownAlertDB values to whichever display module
-- currently exists. Safe to call at any time -- each target module is
-- optional and simply skipped if it hasn't been created yet.

CooldownAlert = CooldownAlert or {}

local preview
local previewTimeLeft = 0

local FONT_OPTIONS = {
    { "Fonts\\FRIZQT__.TTF", "Friz Quadrata" },
    { "Fonts\\ARIALN.TTF", "Arial Narrow" },
    { "Fonts\\MORPHEUS.TTF", "Morpheus" },
    { "Fonts\\skurri.ttf", "Skurri" },
    { "Fonts\\2002.TTF", "2002" },
}

local function ShowPreview()
    if not preview then
        preview = CreateFrame("Frame", nil, UIParent)
        preview:SetSize(64, 64)
        preview.icon = preview:CreateTexture(nil, "BACKGROUND")
        preview.icon:SetPoint("CENTER")
        preview.icon:SetSize(CooldownAlertDB.iconSize, CooldownAlertDB.iconSize)
        preview.icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
        preview.icon:SetTexture("Interface\\Icons\\INV_Misc_PocketWatch_01")
        preview.text = preview:CreateFontString(nil, "OVERLAY", "GameFontNormal")
        preview.text:SetPoint("CENTER")
        preview:SetScript("OnUpdate", function(self, elapsed)
            previewTimeLeft = previewTimeLeft - elapsed
            if previewTimeLeft <= 0 then
                self:Hide()
            else
                self.text:SetText(math.ceil(previewTimeLeft))
            end
        end)
    end

    local db = CooldownAlertDB
    preview:ClearAllPoints()
    preview:SetPoint("CENTER", UIParent, "CENTER", db.posX, db.posY)
    preview:SetScale(CooldownAlert.SupportsCooldownDurationObjects() and 2.5 or 1)
    preview.text:SetFont(db.fontFace, db.fontSize, db.fontFlags)
    preview.text:SetTextColor(db.textColorR, db.textColorG, db.textColorB)
    preview.text:SetAlpha(db.textOpacity)
    preview.text:SetShown(db.showText)
    preview.icon:SetAlpha(db.iconOpacity)
    preview.icon:SetSize(db.iconSize, db.iconSize)
    preview.icon:SetShown(db.showIcon)
    preview.text:SetText("4")
    previewTimeLeft = 4
    preview:Show()
end

local function ApplyAndPreview()
    CooldownAlert.ApplySettings()
    ShowPreview()
end

function CooldownAlert.ApplySettings()
    local db = CooldownAlertDB
    if not db then return end

    if CooldownAlert.TextDisplay and CooldownAlert.TextDisplay.ApplySettings then
        CooldownAlert.TextDisplay.ApplySettings()
    end

    if CooldownAlert.CooldownDisplay and CooldownAlert.CooldownDisplay.ApplySettings then
        CooldownAlert.CooldownDisplay.ApplySettings()
    end
end

local function OpenTextColorPicker()
    if not ColorPickerFrame then return end

    local originalR = CooldownAlertDB.textColorR
    local originalG = CooldownAlertDB.textColorG
    local originalB = CooldownAlertDB.textColorB
    local info = {
        r = originalR,
        g = originalG,
        b = originalB,
        hasOpacity = false,
    }

    info.swatchFunc = function()
        CooldownAlertDB.textColorR, CooldownAlertDB.textColorG, CooldownAlertDB.textColorB =
            ColorPickerFrame:GetColorRGB()
        ApplyAndPreview()
    end
    info.cancelFunc = function()
        CooldownAlertDB.textColorR = originalR
        CooldownAlertDB.textColorG = originalG
        CooldownAlertDB.textColorB = originalB
        ApplyAndPreview()
    end

    if ColorPickerFrame.SetupColorPickerAndShow then
        ColorPickerFrame:SetupColorPickerAndShow(info)
    else
        ColorPickerFrame:SetColorRGB(originalR, originalG, originalB)
        ColorPickerFrame.func = info.swatchFunc
        ColorPickerFrame.cancelFunc = info.cancelFunc
        ColorPickerFrame.hasOpacity = false
        ColorPickerFrame:Show()
    end
end

function CooldownAlert.RegisterSettings()
    local category, layout = Settings.RegisterVerticalLayoutCategory("Cooldown Alert")
    local registeredSettings = {}

    local function TrackSetting(setting, key)
        registeredSettings[#registeredSettings + 1] = { setting = setting, key = key }
    end

    local showText = Settings.RegisterProxySetting(
        category, "COOLDOWN_ALERT_SHOW_TEXT", Settings.VarType.Boolean,
        "Show text", CooldownAlertDB_Defaults.showText,
        function() return CooldownAlertDB.showText end,
        function(value)
            CooldownAlertDB.showText = value
            ApplyAndPreview()
        end
    )
    TrackSetting(showText, "showText")
    Settings.CreateCheckbox(category, showText, "Show the remaining cooldown text.")

    local font = Settings.RegisterProxySetting(
        category, "COOLDOWN_ALERT_FONT_FACE", Settings.VarType.String,
        "Font", CooldownAlertDB_Defaults.fontFace,
        function() return CooldownAlertDB.fontFace end,
        function(value)
            CooldownAlertDB.fontFace = value
            ApplyAndPreview()
        end
    )
    TrackSetting(font, "fontFace")
    Settings.CreateDropdown(category, font, function()
        local options = Settings.CreateControlTextContainer()
        for _, option in ipairs(FONT_OPTIONS) do
            options:Add(option[1], option[2])
        end
        return options:GetData()
    end, "Choose the font used by the cooldown text.")

    local fontSize = Settings.RegisterProxySetting(
        category, "COOLDOWN_ALERT_FONT_SIZE", Settings.VarType.Number,
        "Font size", CooldownAlertDB_Defaults.fontSize,
        function() return CooldownAlertDB.fontSize end,
        function(value)
            CooldownAlertDB.fontSize = value
            ApplyAndPreview()
        end
    )
    TrackSetting(fontSize, "fontSize")
    local fontSizeOptions = Settings.CreateSliderOptions(6, 48, 1)
    fontSizeOptions:SetLabelFormatter(MinimalSliderWithSteppersMixin.Label.Right, function(value)
        return tostring(value)
    end)
    Settings.CreateSlider(category, fontSize, fontSizeOptions, "Change the alert font size.")

    if layout and CreateSettingsButtonInitializer then
        layout:AddInitializer(CreateSettingsButtonInitializer(
            "Text color",
            "Choose",
            OpenTextColorPicker,
            "Choose the cooldown text color.", true
        ))
    end

    local textOpacity = Settings.RegisterProxySetting(
        category, "COOLDOWN_ALERT_TEXT_OPACITY", Settings.VarType.Number,
        "Text opacity", CooldownAlertDB_Defaults.textOpacity,
        function() return CooldownAlertDB.textOpacity end,
        function(value)
            CooldownAlertDB.textOpacity = value
            ApplyAndPreview()
        end
    )
    TrackSetting(textOpacity, "textOpacity")
    local textOpacityOptions = Settings.CreateSliderOptions(0, 1, 0.05)
    textOpacityOptions:SetLabelFormatter(MinimalSliderWithSteppersMixin.Label.Right, function(value)
        return string.format("%d%%", value * 100)
    end)
    Settings.CreateSlider(category, textOpacity, textOpacityOptions, "Change the cooldown text opacity.")

    if layout and CreateSettingsListSectionHeaderInitializer then
        layout:AddInitializer(CreateSettingsListSectionHeaderInitializer("Icon"))
    end

    local showIcon = Settings.RegisterProxySetting(
        category, "COOLDOWN_ALERT_SHOW_ICON", Settings.VarType.Boolean,
        "Show icon", CooldownAlertDB_Defaults.showIcon,
        function() return CooldownAlertDB.showIcon end,
        function(value)
            CooldownAlertDB.showIcon = value
            ApplyAndPreview()
        end
    )
    TrackSetting(showIcon, "showIcon")
    Settings.CreateCheckbox(
        category, showIcon, "Show the spell or item icon behind the remaining-time text."
    )

    local iconSize = Settings.RegisterProxySetting(
        category, "COOLDOWN_ALERT_ICON_SIZE", Settings.VarType.Number,
        "Icon size", CooldownAlertDB_Defaults.iconSize,
        function() return CooldownAlertDB.iconSize end,
        function(value)
            CooldownAlertDB.iconSize = value
            ApplyAndPreview()
        end
    )
    TrackSetting(iconSize, "iconSize")
    local iconSizeOptions = Settings.CreateSliderOptions(16, 128, 1)
    iconSizeOptions:SetLabelFormatter(MinimalSliderWithSteppersMixin.Label.Right, function(value)
        return tostring(value)
    end)
    Settings.CreateSlider(category, iconSize, iconSizeOptions, "Change the spell or item icon size.")

    local iconOpacity = Settings.RegisterProxySetting(
        category, "COOLDOWN_ALERT_ICON_OPACITY", Settings.VarType.Number,
        "Icon opacity", CooldownAlertDB_Defaults.iconOpacity,
        function() return CooldownAlertDB.iconOpacity end,
        function(value)
            CooldownAlertDB.iconOpacity = value
            ApplyAndPreview()
        end
    )
    TrackSetting(iconOpacity, "iconOpacity")
    local iconOpacityOptions = Settings.CreateSliderOptions(0, 1, 0.05)
    iconOpacityOptions:SetLabelFormatter(MinimalSliderWithSteppersMixin.Label.Right, function(value)
        return string.format("%d%%", value * 100)
    end)
    Settings.CreateSlider(category, iconOpacity, iconOpacityOptions, "Change the spell or item icon opacity.")

    if layout and CreateSettingsButtonInitializer then
        layout:AddInitializer(CreateSettingsButtonInitializer(
            "Reset to default", "Reset", function()
                for key, value in pairs(CooldownAlertDB_Defaults) do
                    CooldownAlertDB[key] = value
                end
                for _, registered in ipairs(registeredSettings) do
                    registered.setting:SetValue(CooldownAlertDB_Defaults[registered.key])
                end
                ApplyAndPreview()
            end,
            "Restore all Cooldown Alert settings to their default values.", true
        ))
    end

    Settings.RegisterAddOnCategory(category)
end
