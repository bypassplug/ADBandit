<p align="center">
  <img src="assets/TODO.png" alt="ADBandit" width="600">
</p>

## High priority

- Fix `update()` (Windows)
- Quote user paths in `os.system` calls
- Support USB
- Vuln Scan

## Medium priority

- Make Shodan `QUERY` configurable
- Use real match port in `_format_line`
- `install_adb.bat`: success only if `adb.exe` exists

## Low priority

- Add Linux/macOS ADB installer
- Pin versions in `requirements.txt`
- Add `LICENSE`
- Add tests (`is_adb_installed`, `_format_line`, `get_max_results`)
