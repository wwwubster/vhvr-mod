using System.IO;
using BepInEx;

namespace VHVR.DllManager
{
    [BepInPlugin("org.bepinex.plugins.vhvrdllmanager", "VHVR DLL Manager", "1.0.0")]
    public class DllManagerPlugin : BaseUnityPlugin
    {
        // Whether any file was copied on this launch, in which case VR can only start after a restart.
        public static bool restartNeeded { get; private set; }

        void Awake()
        {
            restartNeeded = GameDataInstaller.CopyChangedFiles(
                Path.Combine(Path.GetDirectoryName(Info.Location), "Valheim_Data"), Logger);
        }
    }
}
