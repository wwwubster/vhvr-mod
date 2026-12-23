using System;
using System.IO;
using System.Linq;
using BepInEx.Logging;
using UnityEngine;

namespace VHVR.DllManager
{
    // Unity only finds XR plugins through UnitySubsystems manifests and native libraries in the game's data folder, and only
    // reads them at engine startup. Mod managers can't install there, so the package carries them in its own Valheim_Data
    // folder and they are copied over here, taking effect on the next launch.
    static class GameDataInstaller
    {
        // Returns whether any file was copied, in which case VR can only start after a restart.
        public static bool CopyChangedFiles(string sourceRoot, ManualLogSource logger)
        {
            if (!Directory.Exists(sourceRoot))
            {
                logger.LogError("Missing " + sourceRoot + ", VR may not start.");
                return false;
            }

            bool copiedAny = false;
            foreach (string source in Directory.GetFiles(sourceRoot, "*", SearchOption.AllDirectories))
            {
                string destination = Path.Combine(Application.dataPath, source.Substring(sourceRoot.Length + 1));
                if (File.Exists(destination) && File.ReadAllBytes(source).SequenceEqual(File.ReadAllBytes(destination)))
                {
                    continue;
                }
                try
                {
                    Directory.CreateDirectory(Path.GetDirectoryName(destination));
                    File.Copy(source, destination, true);
                    logger.LogInfo("Copied " + source + " to " + destination);
                    copiedAny = true;
                }
                catch (Exception e)
                {
                    logger.LogError("Failed to copy " + source + " to " + destination + ": " + e.Message);
                }
            }
            return copiedAny;
        }
    }
}
