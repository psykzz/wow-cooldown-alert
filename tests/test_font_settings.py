import unittest
from pathlib import Path

from lupa import LuaRuntime


ROOT = Path(__file__).resolve().parents[1]

WOW_API = """
UIParent = {}
MinimalSliderWithSteppersMixin = {Label={Right="right"}}
Settings = {VarType={Number="number", Boolean="boolean", String="string"}, settings={}}
function Settings.RegisterVerticalLayoutCategory(name)
    local layout = {initializers={}}
    categoryLayout = layout
    function layout:AddInitializer(initializer)
        table.insert(self.initializers, initializer)
    end
    return name, layout
end
function Settings.RegisterProxySetting(category, id, kind, name, default, getter, setter)
    local setting = {get=getter, set=setter, default=default, id=id}
    function setting:SetValue(value) self.set(value) end
    Settings.settings[id] = setting
    return setting
end
function Settings.CreateCheckbox(category, setting) end
function Settings.CreateDropdown(category, setting, options) end
function Settings.CreateControlTextContainer()
    local container = {data={}}
    function container:Add(value, label) table.insert(self.data, {value=value, label=label}) end
    function container:GetData() return self.data end
    return container
end
function Settings.CreateSliderOptions(minimum, maximum, step)
    local options = {min=minimum, max=maximum, step=step}
    function options:SetLabelFormatter(position, fn) self.format=fn end
    return options
end
function Settings.CreateSlider(category, setting, options, tooltip)
    setting.slider = options
end
function Settings.RegisterAddOnCategory(category) Settings.category = category end
function CreateSettingsButtonInitializer(label, buttonText, fn)
    local initializer = {label=label, data={name=label, buttonText=buttonText}, fn=fn}
    function initializer:GetData() return self.data end
    return initializer
end
function CreateSettingsListSectionHeaderInitializer(label)
    return {label=label, header=true}
end
function CreateFrame(kind)
    local frame = {visible=false}
    function frame:SetSize(width, height) end
    function frame:CreateTexture()
        local texture = {}
        function texture:SetPoint() end
        function texture:SetSize(width, height) self.width, self.height = width, height end
        function texture:SetTexCoord() end
        function texture:SetTexture(value) self.texture = value end
        function texture:SetAlpha(value) self.alpha = value end
        function texture:SetShown(value) self.shown = value end
        return texture
    end
    function frame:CreateFontString()
        local text = {}
        function text:SetPoint() end
        function text:SetFont(face, size, flags)
            self.face, self.size, self.flags = face, size, flags
        end
        function text:SetText(value) self.value = value end
        function text:SetTextColor(r, g, b) self.r, self.g, self.b = r, g, b end
        function text:SetAlpha(value) self.alpha = value end
        function text:SetShown(value) self.shown = value end
        return text
    end
    function frame:SetScript(event, fn) self[event] = fn end
    function frame:ClearAllPoints() end
    function frame:SetPoint(anchor, parent, relative, x, y) self.x, self.y = x, y end
    function frame:SetScale(scale) self.scale = scale end
    function frame:Show() self.visible = true end
    function frame:Hide() self.visible = false end
    function frame:RegisterEvent(event) end
    function frame:UnregisterEvent(event) end
    if kind == "Frame" then lastFrame = frame end
    return frame
end
ColorPickerFrame = {r=0.2, g=0.4, b=0.6}
function ColorPickerFrame:GetColorRGB()
    return self.r, self.g, self.b
end
function ColorPickerFrame:SetupColorPickerAndShow(info)
    self.info = info
end
PsyUtils = {SavedVariables={ApplyDefaults=function(db, defaults)
    for key, value in pairs(defaults) do
        if db[key] == nil then db[key] = value end
    end
end}}
CooldownAlert = {ADDON_NAME="CooldownAlert"}
CooldownAlert.TextDisplay = {
    Create=function() end,
    ApplySettings=function() textApplies = (textApplies or 0) + 1 end,
}
CooldownAlert.CooldownDisplay = {
    Create=function() end,
    ApplySettings=function() cooldownApplies = (cooldownApplies or 0) + 1 end,
}
CooldownAlert.SupportsCooldownDurationObjects = function() return native end
"""


class FontSettingsTests(unittest.TestCase):
    def load(self, native, saved_size):
        lua = LuaRuntime(unpack_returned_tuples=True)
        lua.execute(WOW_API)
        lua.globals().native = native
        lua.globals().CooldownAlertDB = lua.table_from({"fontSize": saved_size})
        for path in ("Core/Constants.lua", "Core/Settings.lua", "Core/Bootstrap.lua"):
            lua.execute((ROOT / path).read_text())
        lua.execute('lastFrame.OnEvent(lastFrame, "ADDON_LOADED", "CooldownAlert")')
        return lua

    def test_native_slider_saves_and_previews_four_seconds(self):
        lua = self.load(True, 34)
        lua.execute("""
        assert(Settings.category == "Cooldown Alert")
        local setting = Settings.settings.COOLDOWN_ALERT_FONT_SIZE
        assert(setting.slider.min == 6 and setting.slider.max == 48)
        assert(setting.slider.step == 1 and setting.get() == 34)
        assert(setting.default == 28)
        setting.set(40)
            assert(CooldownAlertDB.fontSize == 40)
            assert(textApplies == 2 and cooldownApplies == 2)
            assert(lastFrame.visible and lastFrame.text.value == "4")
            assert(lastFrame.text.size == 40 and lastFrame.scale == 2.5)
            lastFrame.OnUpdate(lastFrame, 1.1)
            assert(lastFrame.text.value == 3)
        setting.set(32)
            assert(lastFrame.text.value == "4" and lastFrame.text.size == 32)
            lastFrame.OnUpdate(lastFrame, 3.9)
            assert(lastFrame.visible and lastFrame.text.value == 1)
            lastFrame.OnUpdate(lastFrame, 0.2)
            assert(not lastFrame.visible)
        """)

    def test_text_renderer_uses_its_own_scale(self):
        lua = self.load(False, 28)
        lua.execute("""
            Settings.settings.COOLDOWN_ALERT_FONT_SIZE.set(18)
            assert(CooldownAlertDB.fontSize == 18)
            assert(lastFrame.text.size == 18 and lastFrame.scale == 1)
        """)

    def test_visibility_font_color_and_opacity_are_saved_and_previewed(self):
        lua = self.load(True, 28)
        lua.execute("""
            Settings.settings.COOLDOWN_ALERT_SHOW_TEXT.set(false)
            Settings.settings.COOLDOWN_ALERT_SHOW_ICON.set(false)
            Settings.settings.COOLDOWN_ALERT_FONT_FACE.set("Fonts\\\\MORPHEUS.TTF")
            Settings.settings.COOLDOWN_ALERT_ICON_SIZE.set(72)
            Settings.settings.COOLDOWN_ALERT_TEXT_OPACITY.set(0.35)
            Settings.settings.COOLDOWN_ALERT_ICON_OPACITY.set(0.6)

            assert(CooldownAlertDB.showText == false and CooldownAlertDB.showIcon == false)
            assert(CooldownAlertDB.fontFace == "Fonts\\\\MORPHEUS.TTF")
            assert(CooldownAlertDB.iconSize == 72)
            assert(CooldownAlertDB.textOpacity == 0.35 and CooldownAlertDB.iconOpacity == 0.6)
            assert(lastFrame.text.shown == false and lastFrame.icon.shown == false)
            assert(lastFrame.icon.width == 72 and lastFrame.icon.height == 72)
            assert(lastFrame.text.alpha == 0.35 and lastFrame.icon.alpha == 0.6)
        """)

    def test_color_picker_applies_and_cancels_changes(self):
        lua = self.load(True, 28)
        lua.execute("""
            local initializer = categoryLayout.initializers[1]
            initializer.fn()
            ColorPickerFrame.r, ColorPickerFrame.g, ColorPickerFrame.b = 0.1, 0.2, 0.3
            ColorPickerFrame.info.swatchFunc()
            assert(CooldownAlertDB.textColorR == 0.1)
            assert(lastFrame.text.r == 0.1 and lastFrame.text.g == 0.2)
            local colorRow = categoryLayout.initializers[1]:GetData()
            assert(colorRow.name == "Text color")
            assert(colorRow.buttonText == "Choose")
            ColorPickerFrame.info.cancelFunc()
            assert(CooldownAlertDB.textColorR == 1)
        """)

    def test_reset_button_restores_all_defaults(self):
        lua = self.load(True, 28)
        lua.execute("""
            Settings.settings.COOLDOWN_ALERT_SHOW_TEXT.set(false)
            Settings.settings.COOLDOWN_ALERT_SHOW_ICON.set(false)
            Settings.settings.COOLDOWN_ALERT_FONT_SIZE.set(44)
            Settings.settings.COOLDOWN_ALERT_ICON_SIZE.set(96)
            Settings.settings.COOLDOWN_ALERT_TEXT_OPACITY.set(0.2)
            Settings.settings.COOLDOWN_ALERT_ICON_OPACITY.set(0.3)
            CooldownAlertDB.textColorR = 0.1
            CooldownAlertDB.posX = 25

            assert(categoryLayout.initializers[2].label == "Icon")
            local reset = categoryLayout.initializers[3]
            assert(reset.label == "Reset to default")
            reset.fn()

            for key, value in pairs(CooldownAlertDB_Defaults) do
                assert(CooldownAlertDB[key] == value, key)
            end
            assert(Settings.settings.COOLDOWN_ALERT_FONT_SIZE.get() == 28)
            assert(Settings.settings.COOLDOWN_ALERT_ICON_SIZE.get() == 48)
            assert(lastFrame.text.size == 28)
        """)


if __name__ == "__main__":
    unittest.main()
