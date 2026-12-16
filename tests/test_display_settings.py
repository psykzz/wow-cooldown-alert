import unittest
from pathlib import Path

from lupa import LuaRuntime


ROOT = Path(__file__).resolve().parents[1]

FRAME_API = """
UIParent = {}
function GetTime() return now end

function MakeRegion()
    local region = {shown=true, alpha=1}
    function region:SetPoint() end
    function region:SetSize(width, height) self.width, self.height = width, height end
    function region:SetTexCoord() end
    function region:SetTexture(value) self.texture = value end
    function region:SetFont(face, size, flags) self.face, self.size, self.flags = face, size, flags end
    function region:GetFont() return self.face end
    function region:SetText(value) self.text = value end
    function region:SetTextColor(r, g, b) self.r, self.g, self.b = r, g, b end
    function region:SetAlpha(value) self.alpha = value end
    function region:SetShown(value) self.shown = value end
    function region:SetAllPoints() end
    return region
end

function CreateFrame(kind, name, parent, template)
    local frame = MakeRegion()
    frame.kind, frame.name = kind, name
    function frame:SetScale(value) self.scale = value end
    function frame:SetPoint(anchor, parent, relative, x, y) self.x, self.y = x, y end
    function frame:ClearAllPoints() end
    function frame:Show() self.shown = true end
    function frame:Hide() self.shown = false end
    function frame:SetScript(event, fn) self[event] = fn end
    function frame:SetDrawEdge() end
    function frame:SetDrawSwipe() end
    function frame:SetDrawBling() end
    function frame:SetCountdownMillisecondsThreshold() end
    function frame:SetCooldownFromDurationObject(value) self.duration = value end
    function frame:SetCountdownFont(value) self.countdownFont = value end
    function frame:CreateTexture()
        local texture = MakeRegion()
        self.texture = texture
        return texture
    end
    function frame:CreateFontString()
        local text = MakeRegion()
        self.text = text
        return text
    end
    return frame
end

CooldownAlert = {}
now = 100
CooldownAlert.GetAlertIcon = function(spellID, itemID)
    return itemID and ("item:" .. itemID) or ("spell:" .. spellID)
end
CooldownAlert.GetItemCD = function() return 90, 20, false end
CooldownAlert.GetSpellCD = function() return 90, 20, false end
"""


class DisplaySettingsTests(unittest.TestCase):
    def load(self, display_file):
        lua = LuaRuntime(unpack_returned_tuples=True)
        lua.execute(FRAME_API)
        for path in ("Libs/PsyUtils/PsyUtils.lua", "Core/Constants.lua", display_file):
            lua.execute((ROOT / path).read_text())
        lua.execute("CooldownAlertDB = {}; PsyUtils.SavedVariables.ApplyDefaults(CooldownAlertDB, CooldownAlertDB_Defaults)")
        return lua

    def test_text_display_applies_visibility_color_and_independent_opacity(self):
        lua = self.load("UI/TextDisplay.lua")
        lua.execute("""
            local frame = CooldownAlert.TextDisplay.Create()
            CooldownAlert.TextDisplay.Show(42, 7)
            CooldownAlertDB.showText = false
            CooldownAlertDB.showIcon = true
            CooldownAlertDB.textColorR, CooldownAlertDB.textColorG, CooldownAlertDB.textColorB = 0.1, 0.2, 0.3
            CooldownAlertDB.textOpacity = 0.4
            CooldownAlertDB.iconOpacity = 0.5
            CooldownAlertDB.iconSize = 72
            CooldownAlert.TextDisplay.ApplySettings()

            assert(frame.texture.texture == "item:7")
            assert(not frame.text.shown and frame.texture.shown)
            assert(frame.text.r == 0.1 and frame.text.g == 0.2 and frame.text.b == 0.3)
            assert(frame.texture.width == 72 and frame.texture.height == 72)
            assert(frame.text.alpha == 0.4 and frame.texture.alpha == 0.5)

            now = 90.65
            frame.OnUpdate(frame, 0.65)
            assert(math.abs(frame.text.alpha - (0.5 * 0.4)) < 0.001)
            assert(math.abs(frame.texture.alpha - (0.5 * 0.5)) < 0.001)
        """)

    def test_native_icon_only_alert_fades_from_outer_frame(self):
        lua = self.load("UI/CooldownDisplay.lua")
        lua.execute("""
            C_Spell = {GetSpellCooldownDuration=function() return "duration" end}
            local display = CooldownAlert.CooldownDisplay.Create()
            CooldownAlert.CooldownDisplay.Show(42)
            CooldownAlertDB.showText = false
            CooldownAlertDB.showIcon = true
            CooldownAlertDB.iconOpacity = 0.5
            CooldownAlertDB.iconSize = 80
            CooldownAlert.CooldownDisplay.ApplySettings()

            assert(display.OnUpdate ~= nil)
            assert(display.texture.texture == "spell:42")
            assert(display.texture.width == 80 and display.texture.height == 80)
            display.OnUpdate(display, 0.65)
            assert(math.abs(display.texture.alpha - 0.25) < 0.001)
        """)


if __name__ == "__main__":
    unittest.main()
