# VHVR DLL Manager

Lightweight utility used to install missing DLLs and SteamVR configs that [VHVR Fork](https://thunderstore.io/c/valheim/p/wwwubster/VHVR_Fork/) needs to run Valheim in VR.

## What it does

Unity only loads VR plugins from the game's `valheim_Data` folder, which Thunderstore can't access. When the game starts, this mod copies the files in its `Valheim_Data` folder there if they are missing or different. VHVR Fork then asks users to restart the game.

## Files it copies

- `Plugins/x86_64`: `openvr_api.dll`, `XRSDKOpenVR.dll`, `openxr_loader.dll`, `UnityOpenXR.dll`
- `UnitySubsystems`: the manifests for `XRSDKOpenVR` and `UnityOpenXR`
- `StreamingAssets/SteamVR`: the OpenVR settings and the default SteamVR bindings

## Uninstalling

Uninstalling the mod leaves the additional files in `valheim_Data`. To remove them, delete the files listed above.

## Source

[GitHub](https://github.com/wwwubster/vhvr-mod)
