# Changelog

## 0.12.7
- Documented the `Major.Minor.(UpstreamPatch * 100 + ForkRev)` versioning scheme on the Thunderstore README.

## 0.12.6
- Published backfilled changelog (`0.12.0`–`0.12.5`) and enabled automated changelog updates for future upstream VHVR releases.

## 0.12.5
- Added **Face-Guard Two-Handed Block** (`FaceGuardBlockEnabled = true`, `FaceGuardMaxDistance = 0.70m`): holding a two-handed weapon in front of your VR face/head always blocks incoming hits.

## 0.12.4
- Added **Staged Crossbow Reloads** (`StagedReloadEnabled = true`, `ReloadStages = 3`): latches crossbow string & limb draw progress in ratchet stages so releasing the string mid-draw preserves progress.

## 0.12.3
- Updated package description & README to highlight the **Crossbows Fixed in VR** and **Two-Handed Weapons** fixes.

## 0.12.2
- Updated `icon.png` to a smooth `4x`-supersampled VR headset + crossed Viking swords emblem.

## 0.12.1
- Renamed Thunderstore package to `wwwubster-VHVR_Fork` for ongoing synced updates.

## 0.12.0
- Synced with upstream `brandonmousseau/vhvr-mod` `v0.12.0` and bundled `VRTwoHandedCombatFix`:
  - **Crossbows Fixed in VR**: Fixes the two-handed grip lockup that prevented crossbows from aiming and firing in VR, locks foregrip orientation, and smooths two-handed aim.
  - **Two-Handed Weapons Fixed**: Widens two-handed grip entry angle (`82 deg`) and shaft reach (`0.55m` / `75%`) for two-handed swords, battleaxes, polearms, and sledges.
  - **Fists & Dual-Wield Punching**: Lowers bare-hand speed gate (`1.35 m/s`), widens punch cone (`70 deg`), and scales dual-wield swing thresholds (`0.72x`).
  - **Saints & Sinners Style Swinging (Less Heft)**: Adds spring-damped physical weapon inertia (`HeftScale = 1.0`), `0.22m` tip angular arc momentum, `0.85x` 2H swing speed threshold, and a `0.10s` rolling peak momentum window.

### Upstream `v0.12.0` Release Notes
- OpenXR support
- New input action for the F2 info panel
- New CreatureLODScaler, BuildingLODScaler and PlantLODScaler sliders extend draw distance to reduce pop-in.
- Enemy HUDs now show correctly on the flatscreen mirror
- Immutable config options are now shown in the VHVR settings dialog.
