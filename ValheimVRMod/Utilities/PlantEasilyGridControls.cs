using BepInEx;
using BepInEx.Bootstrap;
using BepInEx.Configuration;
using UnityEngine;
using ValheimVRMod.VRCore;
using ValheimVRMod.VRCore.Backends;

using static ValheimVRMod.Utilities.LogUtils;

namespace ValheimVRMod.Utilities
{
    /**
     * Resizes the planting grid of PlantEasily, an optional third party plugin, when used in VR. While holding the
     * cultivator, hold the non-dominant hand's grab and press the rotate build piece buttons to change the grid columns.
     * hold the non-dominant hand's grab and press the build piece face toward / away buttons to change the grid rows.
     */
    static class PlantEasilyGridControls
    {
        private const string PLUGIN_GUID = "advize.PlantEasily";

        private static bool initialized;
        private static ConfigEntry<bool> modActive;
        private static ConfigEntry<int> rows;
        private static ConfigEntry<int> columns;

        public static bool isActive
        {
            get
            {
                Initialize();
                return rows != null &&
                    modActive.Value &&
                    EquipScript.CurrentMainHandEquipType() == EquipType.Cultivator &&
                    VRInputActions.valheim_Grab.GetState(VRPlayer.nonDominantHandInputSource);
            }
        }

        public static void Update()
        {
            if (!isActive)
            {
                return;
            }
            resize(rows, VRInputActions.valheim_FacePieceAway, VRInputActions.valheim_FacePieceToward);
            resize(columns, VRInputActions.valheim_RotatePieceClockwise, VRInputActions.valheim_RotatePieceCounterclockwise);
        }

        private static void resize(ConfigEntry<int> size, VRBooleanAction increase, VRBooleanAction decrease)
        {
            if (increase.GetStateDown(VRInputSource.Any))
            {
                size.Value++;
            }
            if (decrease.GetStateDown(VRInputSource.Any))
            {
                size.Value = Mathf.Max(size.Value - 1, 1);
            }
        }

        private static void Initialize()
        {
            if (initialized)
            {
                return;
            }
            initialized = true;

            PluginInfo pluginInfo;
            if (!Chainloader.PluginInfos.TryGetValue(PLUGIN_GUID, out pluginInfo) || pluginInfo.Instance == null)
            {
                return;
            }
            ConfigFile config = pluginInfo.Instance.Config;
            if (!config.TryGetEntry("General", "ModActive", out modActive) ||
                !config.TryGetEntry("General", "Rows", out rows) ||
                !config.TryGetEntry("General", "Columns", out columns))
            {
                rows = null;
                LogWarning(
                    "PlantEasily " + pluginInfo.Metadata.Version +
                    " has no ModActive, Rows or Columns setting, its grid can't be resized in VR.");
            }
        }
    }
}
