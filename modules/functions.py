import os
import sys
import time as t

#scrcpy 
import shutil
import platform
import subprocess

from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt
from rich import box

from modules.query import get_api, simple_query, advanced_query

console = Console()

CurrentDir = os.path.dirname(os.path.abspath(__file__))

# Cross-platform target to silence a command's output:
#   'nul' on Windows, '/dev/null' on Unix.
DEVNULL = os.devnull


def run_quiet(cmd):
    """Run a shell command, discarding its stdout/stderr on any OS."""
    os.system(cmd + " >> " + DEVNULL + " 2>&1")


def _is_valid_adb(executable_path):
    """Verify that the binary actually executes and is genuine ADB."""
    try:
        startupinfo = None
        if platform.system() == "Windows":
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

        result = subprocess.run(
            [executable_path, "version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=3,
            startupinfo=startupinfo,
        )
        return result.returncode == 0 and "Android Debug Bridge" in result.stdout
    except (OSError, subprocess.SubprocessError):
        return False


def is_adb_installed():
    """Check if ADB is installed and working properly on the system."""

    adb_in_path = shutil.which("adb") or shutil.which("adb.exe")
    if adb_in_path and _is_valid_adb(adb_in_path):
        return True

    if platform.system() == "Windows":
        candidate_paths = []

        
        for env_var in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
            sdk_path = os.environ.get(env_var)
            if sdk_path:
                candidate_paths.append(os.path.join(sdk_path, "platform-tools", "adb.exe"))

        #Winregs
        try:
            import winreg
            reg_paths = [
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Android Studio", "SdkPath"),
                (winreg.HKEY_CURRENT_USER, r"Software\Android Studio", "SdkPath"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Android SDK Tools", "Path"),
            ]
            for hkey, subkey, value_name in reg_paths:
                try:
                    with winreg.OpenKey(hkey, subkey) as key:
                        sdk_path, _ = winreg.QueryValueEx(key, value_name)
                        candidate_paths.append(os.path.join(sdk_path, "platform-tools", "adb.exe"))
                except OSError:
                    continue
        except ImportError:
            pass

        local_app_data = os.environ.get("LOCALAPPDATA", "")
        user_profile = os.environ.get("USERPROFILE", "")
        program_files = os.environ.get("ProgramFiles", r"C:\Program Files")
        program_files_x86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")

        candidate_paths.extend([
            os.path.join(local_app_data, r"Android\Sdk\platform-tools\adb.exe"),
            r"C:\adb\adb.exe",
            r"C:\platform-tools\adb.exe",
            r"C:\Android\platform-tools\adb.exe",
            os.path.join(program_files, r"Android\platform-tools\adb.exe"),
            os.path.join(program_files_x86, r"Android\android-sdk\platform-tools\adb.exe"),
            os.path.join(program_files_x86, r"Minimal ADB and Fastboot\adb.exe"),
            os.path.join(user_profile, r"scoop\apps\adb\current\adb.exe"),
            r"C:\ProgramData\chocolatey\bin\adb.exe",
        ])

        # Validar cada candidato encontrado
        for path in candidate_paths:
            if os.path.isfile(path) and _is_valid_adb(path):
                return True

    return False



def set_window_title(title):
    """Set the terminal window title (cmd.exe on Windows, ANSI elsewhere)."""
    if os.name == "nt":
        os.system("title " + title)
    else:
        sys.stdout.write("\033]2;" + title + "\a")
        sys.stdout.flush()


def info(msg):
    console.print(f"[green]\\[[red]+[green]][/green] {msg}")


def not_connected():
    info("No devices connected yet.")


def prompt_sub(label):
    return Prompt.ask(
        f"    [red]└──>[/red] ghost[green]([red]{label}[green])[white] >[/white]",
        default="",
        show_default=False,
    ).strip()


# ═══════════════════════════════════════════════════════════════════════════════
#  FUNCTIONALITY (one function per menu option)
# ═══════════════════════════════════════════════════════════════════════════════

def run_simple_query():
    api = get_api()
    if api is None:
        info("Couldn't connect to device.")
    else:
        simple_query(api)


def run_advanced_query():
    api = get_api()
    if api is None:
        info("Couldn't connect to device.")
    else:
        advanced_query(api)


def connected_devices(device_name):
    if not device_name:
        info("Couldn't connect to device.")
    else:
        os.system("adb devices -l")


def disconnect(device_name):
    if not device_name:
        info("Couldn't connect to device.")
    else:
        os.system("adb disconnect")


def connect():
    info("Enter the IP address of the device.")
    try:
        device_name = prompt_sub("connect_device")
    except KeyboardInterrupt:
        return None
    if device_name in ('', '27'):
        return None
    os.system("adb connect " + device_name + ":5555")
    return device_name


def shell(device_name):
    if not device_name:
        info("Couldn't connect to device.")
    else:
        os.system("adb -s " + device_name + " shell")


def install_apk(device_name):
    if not device_name:
        info("Couldn't connect to device.")
    else:
        info("Enter the apk location.")
        apk_location = prompt_sub("apk_install")
        os.system("adb -s " + device_name + " install " + apk_location)
        console.print("[green]Apk Installed.[/green]")


def screen_record(device_name):
    if not device_name:
        info("Couldn't connect to device.")
    else:
        info("Video recording started.")
        os.system("adb -s " + device_name + " shell screenrecord /sdcard/screen.mp4")
        info("Enter the directory where you want to save the video.")
        place_location = prompt_sub("screen_record")
        os.system("adb -s " + device_name + " pull /sdcard/screen.mp4 " + place_location)


def screenshot(device_name):
    if not device_name:
        info("Couldn't connect to device.")
    else:
        os.system("adb -s " + device_name + " shell screencap /sdcard/screen.png")
        info("Enter the location where you want to save the screenshot.")
        place_location = prompt_sub("screenshot")
        os.system("adb -s " + device_name + " pull /sdcard/screen.png " + place_location)


def restart_server():
    info("Restarting Bypassplug Server...")
    run_quiet("adb disconnect")
    run_quiet("adb kill-server")
    run_quiet("adb start-server")
    t.sleep(4)


def pull_files(device_name):
    if not device_name:
        not_connected()
    else:
        info("Enter a file location on the device.")
        file_location = prompt_sub("file_pull")
        info("Enter a location to save the file.")
        place_location = prompt_sub("file_pull")
        os.system("adb -s " + device_name + " pull " + file_location + " " + place_location)


def reboot(device_name):
    if not device_name:
        not_connected()
    else:
        os.system("adb -s " + device_name + " reboot ")


def uninstall_app(device_name):
    if not device_name:
        not_connected()
    else:
        info("Enter a package name.")
        package_name = prompt_sub("app_delete")
        os.system("adb -s " + device_name + " uninstall " + package_name)


def logcat(device_name):
    if not device_name:
        not_connected()
    else:
        os.system("adb -s " + device_name + " logcat ")


def system_dump(device_name):
    if not device_name:
        not_connected()
    else:
        os.system("adb -s " + device_name + " shell dumpsys")


def list_apps(device_name):
    if not device_name:
        not_connected()
    else:
        os.system("adb -s " + device_name + " shell pm list packages -f")


def run_app(device_name):
    if not device_name:
        not_connected()
    else:
        info("Enter a package name.")
        package_name = prompt_sub("app_run")
        os.system("adb -s " + device_name + " shell monkey -p " + package_name + " -v 500")


def port_forward(device_name):
    if not device_name:
        not_connected()
    else:
        info("Enter a port on the device.")
        port_device = prompt_sub("port_forward")
        info("Enter a port to forward it to.")
        forward_port = prompt_sub("port_forward")
        os.system("adb -s " + device_name + " forward tcp:" + port_device + " tcp:" + forward_port)


def wpa_supplicant(device_name):
    try:
        info("Enter where you would like to save the file.")
        location = prompt_sub("wpa_grub")
        os.system("adb -s " + str(device_name) + " shell " + "su -c 'cp /data/misc/wifi/wpa_supplicant.conf /sdcard/'")
        os.system("adb -s " + str(device_name) + " pull /sdcard/wpa_supplicant.conf " + location)
    except KeyboardInterrupt:
        if not device_name:
            not_connected()


def mac_inet(device_name):
    if not device_name:
        not_connected()
    else:
        os.system("adb -s " + device_name + " shell ip address show wlan0")


def export_apk(device_name):
    if not device_name:
        not_connected()
    else:
        info("Enter a package name.")
        package_name = prompt_sub("pull_apk")
        os.system("adb -s " + device_name + " shell pm path " + package_name)
        info("Enter the path to apk.")
        path = prompt_sub("pull_apk")
        info("Enter the location to store the apk.")
        location = prompt_sub("pull_apk")
        os.system("adb -s " + device_name + " pull " + path + " " + location)


def battery(device_name):
    if not device_name:
        not_connected()
    else:
        os.system("adb -s " + device_name + " shell dumpsys battery")


def network_status(device_name):
    if not device_name:
        not_connected()
    else:
        os.system("adb -s " + device_name + " shell netstat")


def wifi_toggle(device_name):
    if not device_name:
        not_connected()
    else:
        info("To turn Wi-Fi back on, the device should be plugged in.")
        on_off = Prompt.ask(
            "[green]    \\[[red]+[green]][/green] Would you like to turn the WiFi on/off"
        ).strip()
        if on_off == 'off':
            command = " shell svc wifi disable"
        else:
            command = " shell svc wifi enable"
        os.system("adb -s " + device_name + command)


def remove_passcode(device_name):
    if not device_name:
        not_connected()
    else:
        console.rule("[red]REMOVING PASSWORD[/red]")
        os.system("adb -s " + device_name + " shell su 0 'rm /data/system/gesture.key'")
        os.system("adb -s " + device_name + " shell su 0 'rm /data/system/locksettings.db'")
        os.system("adb -s " + device_name + " shell su 0 'rm /data/system/locksettings.db-wal'")
        os.system("adb -s " + device_name + " shell su 0 'rm /data/system/locksettings.db-shm'")
        console.rule("[red]REMOVING PASSWORD[/red]")


def key_events(device_name):
    if not device_name:
        not_connected()
    else:
        keycodes = Table(box=box.MINIMAL, show_header=True, header_style="bold green")
        keycodes.add_column("Code", style="red", justify="right")
        keycodes.add_column("Key", style="white")
        for code, name in KEYCODES:
            keycodes.add_row(str(code), name)
        console.print(keycodes)

        info("Enter a keycode option number.")
        num = prompt_sub("keycode")
        os.system("adb -s " + device_name + " shell input keyevent " + num)


def current_event(device_name):
    if not device_name:
        not_connected()
    else:
        os.system("adb -s " + device_name + " shell dumpsys activity")


def update():
    os.system("chmod +x update.sh && ./update.sh")


def stop_server():
    run_quiet("adb disconnect")
    run_quiet("adb kill-server")
    info("Bypassplug Server stopped.")

def _find_scrcpy_executable():
    """Localiza el binario de scrcpy. Devuelve la ruta o None."""
    # 1. Variable de entorno, si el usuario la define
    env_path = os.environ.get("SCRCPY_PATH")
    if env_path and os.path.isfile(env_path):
        return env_path

    # 2. En el PATH del sistema
    for name in ("scrcpy", "scrcpy.exe"):
        found = shutil.which(name)
        if found:
            return found

    # 3. Rutas típicas de instalación según el SO
    candidates = []
    if platform.system() == "Windows":
        local = os.environ.get("LOCALAPPDATA", "")
        candidates += [
            r"C:\Program Files\scrcpy\scrcpy.exe",
            r"C:\Program Files (x86)\scrcpy\scrcpy.exe",
            os.path.join(local, "Programs", "scrcpy", "scrcpy.exe"),
            os.path.join(os.environ.get("USERPROFILE", ""),
                         "scoop", "apps", "scrcpy", "current", "scrcpy.exe"),
            r"C:\ProgramData\chocolatey\bin\scrcpy.exe",
        ]
    else:
        candidates += [
            "/usr/bin/scrcpy",
            "/usr/local/bin/scrcpy",
            "/opt/homebrew/bin/scrcpy",
        ]

    for path in candidates:
        if path and os.path.isfile(path):
            return path

    return None

def launch_scrcpy(device_id=None):
    """Lanza scrcpy para ver y controlar el dispositivo en vivo."""
    # --- ARREGLO: salir pronto si no hay dispositivo ---
    if not device_id:
        console.print("[bold red]No hay dispositivo seleccionado.[/] "
                      "Selecciona uno antes de lanzar scrcpy.")
        return False

    executable = _find_scrcpy_executable()
    if not executable:
        console.print(
            "[bold red]scrcpy no encontrado.[/] Instálalo "
            "(https://github.com/Genymobile/scrcpy) o define la variable "
            "de entorno [cyan]SCRCPY_PATH[/] con la ruta al ejecutable."
        )
        return False

    cmd = [executable, "-s", device_id]

    console.print(f"[#8b5cf6]Lanzando scrcpy para[/] [bold]{device_id}[/]...")
    try:
        result = subprocess.call(cmd)
        return result == 0
    except FileNotFoundError:
        console.print("[bold red]No se pudo ejecutar scrcpy.[/]")
        return False


# ═══════════════════════════════════════════════════════════════════════════════
#  KEYCODE TABLE (option 26)
# ═══════════════════════════════════════════════════════════════════════════════

KEYCODES = [
    (0, "KEYCODE_UNKNOWN"), (1, "KEYCODE_MENU"), (2, "KEYCODE_SOFT_RIGHT"),
    (3, "KEYCODE_HOME"), (4, "KEYCODE_BACK"), (5, "KEYCODE_CALL"),
    (6, "KEYCODE_ENDCALL"), (7, "KEYCODE_0"), (8, "KEYCODE_1"),
    (9, "KEYCODE_2"), (10, "KEYCODE_3"), (11, "KEYCODE_4"),
    (12, "KEYCODE_5"), (13, "KEYCODE_6"), (14, "KEYCODE_7"),
    (15, "KEYCODE_8"), (16, "KEYCODE_9"), (17, "KEYCODE_STAR"),
    (18, "KEYCODE_POUND"), (19, "KEYCODE_DPAD_UP"), (20, "KEYCODE_DPAD_DOWN"),
    (21, "KEYCODE_DPAD_LEFT"), (22, "KEYCODE_DPAD_RIGHT"), (23, "KEYCODE_DPAD_CENTER"),
    (24, "KEYCODE_VOLUME_UP"), (25, "KEYCODE_VOLUME_DOWN"), (26, "KEYCODE_POWER"),
    (27, "KEYCODE_CAMERA"), (28, "KEYCODE_CLEAR"), (29, "KEYCODE_A"),
    (30, "KEYCODE_B"), (31, "KEYCODE_C"), (32, "KEYCODE_D"),
    (33, "KEYCODE_E"), (34, "KEYCODE_F"), (35, "KEYCODE_G"),
    (36, "KEYCODE_H"), (37, "KEYCODE_I"), (38, "KEYCODE_J"),
    (39, "KEYCODE_K"), (40, "KEYCODE_L"), (41, "KEYCODE_M"),
    (42, "KEYCODE_N"), (43, "KEYCODE_O"), (44, "KEYCODE_P"),
    (45, "KEYCODE_Q"), (46, "KEYCODE_R"), (47, "KEYCODE_S"),
    (48, "KEYCODE_T"), (49, "KEYCODE_U"), (50, "KEYCODE_V"),
    (51, "KEYCODE_W"), (52, "KEYCODE_X"), (53, "KEYCODE_Y"),
    (54, "KEYCODE_Z"), (55, "KEYCODE_COMMA"), (56, "KEYCODE_PERIOD"),
    (57, "KEYCODE_ALT_LEFT"), (58, "KEYCODE_ALT_RIGHT"), (59, "KEYCODE_SHIFT_LEFT"),
    (60, "KEYCODE_SHIFT_RIGHT"), (61, "KEYCODE_TAB"), (62, "KEYCODE_SPACE"),
    (63, "KEYCODE_SYM"), (64, "KEYCODE_EXPLORER"), (65, "KEYCODE_ENVELOPE"),
    (66, "KEYCODE_ENTER"), (67, "KEYCODE_DEL"), (68, "KEYCODE_GRAVE"),
    (69, "KEYCODE_MINUS"), (70, "KEYCODE_EQUALS"), (71, "KEYCODE_LEFT_BRACKET"),
    (72, "KEYCODE_RIGHT_BRACKET"), (73, "KEYCODE_BACKSLASH"), (74, "KEYCODE_SEMICOLON"),
    (75, "KEYCODE_APOSTROPHE"), (76, "KEYCODE_SLASH"), (77, "KEYCODE_AT"),
    (78, "KEYCODE_NUM"), (79, "KEYCODE_HEADSETHOOK"), (80, "KEYCODE_FOCUS"),
    (81, "KEYCODE_PLUS"), (82, "KEYCODE_MENU"), (83, "KEYCODE_NOTIFICATION"),
    (84, "KEYCODE_SEARCH"), (85, "TAG_LAST_KEYCODE"),
]