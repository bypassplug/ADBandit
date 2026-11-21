import os
import time as t

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich import box

from modules import functions

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ═══════════════════════════════════════════════════════════════════════════════
#  TODO: Add ADB Autoinstaller
#  TODO: Support USB and TCP/IP  
# ═══════════════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════════════
#  BRANDING PALETTE  (sunset / synthwave colors taken from the ADBandit logo)
# ═══════════════════════════════════════════════════════════════════════════════

C_BLUE   = "#5b6cf0"   # indigo-blue  -> top of the logo gradient
C_PURPLE = "#9d4edd"   # purple       -> logo outline / frame
C_PINK   = "#ff4d8d"   # hot pink     -> core of the logo
C_ORANGE = "#ff9e4f"   # amber-orange -> bottom of the logo gradient

console = Console()

# Device the session is currently attached to (set via option 5).
device_name = None

# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN MENU
# ═══════════════════════════════════════════════════════════════════════════════

MENU_OPTIONS = [
    ("1",  "🔍", "Simple Query",   "Quick search (first 100 results)"),
    ("2",  "🌐", "Advanced Query", "Full search (all results, capped by MAX_RESULTS)"),
    ("3",  "📱", "Connected Devices",     "Show connected Android devices"),
    ("4",  "🔌", "Disconnect",            "Disconnect all devices"),
    ("5",  "🔗", "Connect",               "Connect to a new device by IP"),
    ("6",  "💻", "Shell",                 "Start a shell session on the device"),
    ("7",  "📦", "Install APK",           "Install an apk on the device"),
    ("8",  "🎥", "Screen Record",         "Capture screen video on the device"),
    ("9",  "📸", "Screenshot",            "Take a screenshot on the device"),
    ("10", "♻️",  "Restart Server",        "Restart the Bypassplug server"),
    ("11", "📂", "Pull Files",            "Pull files from the device"),
    ("12", "⏻",  "Reboot",                "Reboot / turn off the device"),
    ("13", "🗑️",  "Uninstall App",         "Delete an app by package name"),
    ("14", "📋", "Logcat",                "Show device logs"),
    ("15", "🧾", "System Dump",           "Dump the entire system (dumpsys)"),
    ("16", "📜", "List Apps",             "List all installed packages"),
    ("17", "▶️",  "Run App",               "Run an application by package name"),
    ("18", "↪️",  "Port Forward",          "Forward a TCP port from the device"),
    ("19", "📶", "Wpa_supplicant",        "Pull the wpa_supplicant.conf file"),
    ("20", "🧩", "Mac / Inet",            "Show wlan0 IP / MAC address"),
    ("21", "📤", "Export APK",            "Export an installed apk"),
    ("22", "🔋", "Battery",               "Show battery status"),
    ("23", "🌐", "Network Status",        "Show netstat output"),
    ("24", "📡", "Wi-Fi On/Off",          "Enable or disable Wi-Fi"),
    ("25", "🔓", "Remove Passcode",       "Remove the device lock (requires root)"),
    ("26", "⌨️",  "Key Events",            "Send button presses / key events"),
    ("27", "🪟", "Current Event",         "Show the current foreground activity"),
    ("28", "⬆️",  "Scrcpy",                "Start Scrcpy for screen mirroring"),
    ("29", "⬆️",  "Update",                "Update the Bypassplug framework"),
    ("30", "🚪", "Exit",               "Stop the server and exit"),
]


def render_menu():
    table = Table(
        box=box.SIMPLE_HEAVY,
        show_header=False,
        pad_edge=False,
        expand=False,
    )
    table.add_column("key", style=f"bold {C_ORANGE}", justify="right", no_wrap=True)
    table.add_column("icon", no_wrap=True)
    table.add_column("title", style=f"bold {C_PINK}", no_wrap=True)
    table.add_column("desc", style="white")

    for key, icon, title, desc in MENU_OPTIONS:
        table.add_row(f"[{key}]", icon, title, desc)

    console.print(
        Panel(
            table,
            title=f"[bold {C_BLUE}]Bypassplug Framework[/]",
            subtitle=f"[{C_ORANGE}]Android Remote Access[/]",
            border_style=C_PURPLE,
            box=box.DOUBLE,
        )
    )

def prompt_main():
    return Prompt.ask(
        f"[{C_PINK}]Bypassplug[{C_PURPLE}]([{C_ORANGE}]main_menu[{C_PURPLE}])[white] >[/white]",
        default="",
        show_default=False,
    ).strip()

def check_adb():
    if functions.is_adb_installed():
        return

    while True:
        resp = console.input(
            f"[{C_PINK}]ADB not installed. Do you want to install it? (Y/n)[/] "
        )
        if resp == "Y":
            bat = os.path.join(BASE_DIR, "install_adb.bat")
            os.system(f'"{bat}"')
            console.print(
                f"[{C_ORANGE}]Installation started. Restart ADBandit once it finishes.[/]"
            )
            raise SystemExit
        elif resp == "n":
            raise SystemExit


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN LOOP
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    global device_name

    check_adb()

    render_menu()
    option = prompt_main()

    while True:

        if option == '1':
            functions.run_simple_query()
            option = prompt_main()

        elif option == '2':
            functions.run_advanced_query()
            option = prompt_main()

        elif option == '3':
            functions.connected_devices(device_name)
            option = prompt_main()

        elif option == '4':
            functions.disconnect(device_name)
            option = prompt_main()

        elif option == '5':
            device_name = functions.connect()
            option = prompt_main()

        elif option == '6':
            functions.shell(device_name)
            option = prompt_main()

        elif option == '7':
            functions.install_apk(device_name)
            option = prompt_main()

        elif option == '8':
            functions.screen_record(device_name)
            option = prompt_main()

        elif option == '9':
            functions.screenshot(device_name)
            option = prompt_main()

        elif option == '10':
            functions.restart_server()
            option = prompt_main()

        elif option == '11':
            functions.pull_files(device_name)
            option = prompt_main()

        elif option == '12':
            functions.reboot(device_name)
            option = prompt_main()

        elif option == '13':
            functions.uninstall_app(device_name)
            option = prompt_main()

        elif option == '14':
            functions.logcat(device_name)
            option = prompt_main()

        elif option == '15':
            functions.system_dump(device_name)
            option = prompt_main()

        elif option == '16':
            functions.list_apps(device_name)
            option = prompt_main()

        elif option == '17':
            functions.run_app(device_name)
            option = prompt_main()

        elif option == '18':
            functions.port_forward(device_name)
            option = prompt_main()

        elif option == '19':
            functions.wpa_supplicant(device_name)
            option = prompt_main()

        elif option == '20':
            functions.mac_inet(device_name)
            option = prompt_main()

        elif option == '21':
            functions.export_apk(device_name)
            option = prompt_main()

        elif option == '22':
            functions.battery(device_name)
            option = prompt_main()

        elif option == '23':
            functions.network_status(device_name)
            option = prompt_main()

        elif option == '24':
            functions.wifi_toggle(device_name)
            option = prompt_main()

        elif option == '25':
            functions.remove_passcode(device_name)
            option = prompt_main()

        elif option == '26':
            functions.key_events(device_name)
            option = prompt_main()

        elif option == '27':
            functions.current_event(device_name)
            option = prompt_main()

        elif option == '28':
            functions.launch_scrcpy(device_name)
            option = prompt_main()

        elif option == '29':
            functions.update()
            option = prompt_main()

        elif option == '':
            option = prompt_main()

        elif option == '30':
            functions.stop_server()
            raise SystemExit

        else:
            console.print(f"[{C_PINK}]ghost: error: invalid command[/]")
            option = prompt_main()


# ═══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    functions.set_window_title("Bypassplug Framework")
    functions.info(f"[{C_ORANGE}]Starting bypassplug Server...")
    functions.run_quiet("adb tcpip 5555")
    t.sleep(1)
    console.clear()
    try:
        main()
    except (KeyboardInterrupt, SystemExit):
        pass