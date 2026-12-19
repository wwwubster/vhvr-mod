# VHVR Fork (Two-Handed Weapons, Crossbows, Controls & One-Click Install)

A fork of [VHVR](https://github.com/brandonmousseau/vhvr-mod), the Valheim VR mod, based on **VHVR 0.12.0**. It replaces VHVR directly — do not install both.

In `0.13.x`, combat fixes are built directly into VHVR instead of shipping the old `VRTwoHandedCombatFix` plugin (removed in `0.13.0`).

## Install

Install with a Thunderstore mod manager (r2modman / Thunderstore App) and launch the game. On the first launch, the mod copies its required VR files into the game folder and asks you to restart once — no manual file copying required.

## Differences from VHVR

### Weapons & Combat
- **Two-handed grip**: Grip two-handed weapons by holding grip on the free hand only (your weapon hand already holds the weapon).
- **Two-handed face block**: Block with a two-handed weapon by holding it horizontally in front of your face (the Realistic block setting keeps the old behavior).
- **Crossbow grab fix**: Prevents grabbing the crossbow by accident while holding a bolt during loading.
- **Toggle grip**: Optional toggle-grip settings separately for melee weapons, crossbows, and staves (all off by default).
- **Staves**: Optional one-handed staff charging, and an option to require two hands for casting (both off by default).
- **Trigger actions**: Throw items and use secondary attacks with the trigger alone.
- **Pickaxes**: More accurate digging, especially downwards.

### Controls, Map & Ships
- **Ships**: Ship controls and the wind indicator follow the ship's frame.
- **Sprint**: Pushing up on the right stick no longer toggles sprint. Sprint only uses its SteamVR binding.
- **Minimap**: Zooms one step per press, and only while it's shown (holding still zooms the large map).
- **Input actions**: Includes the missing `ToggleInfoPanel` SteamVR input action.

### Installation
- Everything installs through Thunderstore, with no manual file copying.

## Versioning

Starting at `0.13.0`, this fork uses its own version numbers (still based on upstream `0.12.0`), replacing the old `0.12.x` (`UpstreamPatch * 100 + ForkRev`) scheme used in earlier releases.

## Source and issues

[GitHub — wwwubster/vhvr-mod](https://github.com/wwwubster/vhvr-mod)
