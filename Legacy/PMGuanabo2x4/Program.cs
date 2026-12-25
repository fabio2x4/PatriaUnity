using System;
using System.IO;

namespace PMGuanabo2x4
{
    /// <summary>
    /// The main class.
    /// </summary>
    public static class Program
    {
        /// <summary>
        /// The main entry point for the application.
        /// </summary>
        // The old "#if WINDOWS || LINUX" guard around this class was an XNA-era
        // platform split driven by DefineConstants. DesktopGL builds one binary
        // for Windows, Linux and macOS, so the guard only served to hide Main.
        [STAThread]
        static int Main(string[] args)
        {
            //--- Under a debugger the exception should stop where it is thrown, not here.
            if (System.Diagnostics.Debugger.IsAttached)
            {
                using (var game = new Game2x4(args))
                    game.Run();

                return 0;
            }

            try
            {
                using (var game = new Game2x4(args))
                    game.Run();

                return 0;
            }
            catch (Exception e)
            {
                WriteCrashLog(e);
                return 1;
            }
        }

        /// <summary>Where a crash is written: beside the save, since a WinExe has no console to say it on.</summary>
        public static string CrashLogPath { get; set; } = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Patria", "crash.log");

        private static void WriteCrashLog(Exception e)
        {
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(CrashLogPath));
                File.AppendAllText(CrashLogPath,
                    DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + "  version " + System.Diagnostics.FileVersionInfo.GetVersionInfo(Environment.ProcessPath).FileVersion
                    + "  " + Environment.OSVersion + Environment.NewLine + e + Environment.NewLine + Environment.NewLine);
            }
            catch (Exception)
            {
            }
        }
    }
}
