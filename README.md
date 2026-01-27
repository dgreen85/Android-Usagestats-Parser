# Android Usagestats Parser

A Python script to parse and analyze screen time data from Android's Digital Wellbeing using ADB, without requiring root access.

## Overview

Android's Digital Wellbeing tracks all your app usage, but Google doesn't provide an easy way to export this data. This tool uses Android Debug Bridge (ADB) to extract usage statistics and provides a detailed breakdown of your screen time.

## Features

- ✅ **No root required** - Uses ADB's `dumpsys` command
- 📊 **Detailed statistics** - App-level breakdown with launch counts
- 📅 **Year filtering** - Focus on specific time periods
- 📁 **CSV export** - Easy analysis in Excel or other tools
- 🔍 **Friendly app names** - Converts package names to readable names

## Requirements

- Python 3.6 or higher
- Android device with USB debugging enabled
- ADB (Android Debug Bridge) installed
- USB cable to connect your device

## Installation

1. Clone this repository:
```bash
git clone https://github.com/dgreen85/android-usagestats-parser.git
cd android-usagestats-parser
```

2. No additional Python packages required - uses only standard library!

## Quick Start

### Step 1: Enable USB Debugging

1. Go to **Settings** → **About Phone**
2. Tap **Build Number** 7 times to enable Developer Options
3. Go back to **Settings** → **System** → **Developer Options**
4. Enable **USB Debugging**
5. Connect your phone via USB and authorize the computer

### Step 2: Install ADB

**Windows:**
- Download [SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools)
- Extract to `C:\platform-tools`
- Add to PATH or navigate to the folder in Command Prompt

**Mac:**
```bash
brew install android-platform-tools
```

**Linux:**
```bash
sudo apt-get install android-tools-adb
```

### Step 3: Extract Usage Data

```bash
# Verify device is connected
adb devices

# Dump usage statistics to file
adb shell dumpsys usagestats > usagestats_full.txt
```

### Step 4: Parse the Data

```bash
# Parse all data
python parse_usagestats.py

# Filter to a specific year
python parse_usagestats.py usagestats_full.txt --year 2025

# Use a different input file
python parse_usagestats.py my_dump.txt
```

## Usage

```
python parse_usagestats.py [input_file] [--year YEAR]

Arguments:
  input_file    Path to dumpsys output file (default: usagestats_full.txt)
  --year YEAR   Filter results to a specific year (optional)

Examples:
  python parse_usagestats.py
  python parse_usagestats.py usagestats_full.txt --year 2025
  python parse_usagestats.py my_data.txt
```

## Output

The script generates:

1. **Console Summary** - Top 30 apps with screen time and launch counts
2. **CSV File** - Complete data export (`screen_time.csv` or `screen_time_YEAR.csv`)

Example output:
```
Parsing Android Usage Stats...
Filtering to year: 2025
======================================================================

Total apps: 127
Total screen time (visible): 1234.5 hours (74070 minutes)
Average per day (assuming full year): 3.4 hours

======================================================================
TOP 30 APPS BY SCREEN TIME
======================================================================
Rank  App                                Time (hrs)  Launches  
----------------------------------------------------------------------
1     Chrome                             245.3       1523      
2     YouTube                            189.7       892       
3     Reddit                             156.2       734       
...
```

## CSV Structure

The exported CSV contains:
- Rank
- App Name (friendly name)
- Package Name (Android identifier)
- Time Used (minutes)
- Time Visible (minutes)
- Time Visible (hours)
- Last Used (timestamp)
- Launch Count

## Extending App Names

The script includes friendly names for common apps. To add your own:

1. Open `parse_usagestats.py`
2. Find the `get_app_friendly_name()` function
3. Add entries to the `name_map` dictionary:

```python
name_map = {
    'com.your.package': 'Your App Name',
    # ... more mappings
}
```

## Troubleshooting

**"No apps found"**
- Make sure the dump file isn't empty
- Try running `adb shell dumpsys usagestats` again
- Check that your device has usage data recorded

**"Device unauthorized"**
- Check your phone for the USB debugging authorization prompt
- Try running `adb devices` and accept the prompt

**"adb: command not found"**
- Make sure ADB is installed and in your PATH
- On Windows, navigate to the platform-tools folder before running commands

**Permission denied errors**
- The `dumpsys` command doesn't require root access
- Make sure USB debugging is enabled
- Some manufacturers may restrict certain dumpsys services

## Privacy Note

This tool only accesses data that's already visible in your Digital Wellbeing app. It doesn't collect, transmit, or share any data. All processing happens locally on your computer.

## Why This Tool?

- **Digital Wellbeing has no export** - Google doesn't provide built-in data export
- **Third-party apps are limited** - Most can only access recent data (2 weeks or less)
- **Historical data access** - Get months or years of usage data
- **No root required** - Works on any Android device with USB debugging
- **Data ownership** - Your data stays on your computer

## Related Tools

For users with root access who want to parse the raw Digital Wellbeing database files:
- [ALEAPP](https://github.com/abrignoni/ALEAPP) - Android forensics tool
- [Android-Usagestats-XML-Protobuf](https://github.com/abrignoni/Android-Usagestats-XML-Protobuf) - Database parser

## Contributing

Contributions are welcome! Please feel free to:
- Add more app name mappings
- Improve parsing accuracy
- Add visualization features
- Report bugs or suggest features

## License

MIT License - See [LICENSE](LICENSE) file for details

## Author

David Green
- Website: [dsgreen.io](https://dsgreen.io)
- GitHub: [@dsgreen](https://github.com/dgreen85)

## Acknowledgments

- Inspired by the Android forensics community's work on usagestats parsing
- Thanks to Alexis Brignoni and Yogesh Khatri for their forensics tools
- Built after extensive research into Android's usage statistics system

## Blog Post

For a detailed walkthrough and explanation, see the blog post:
[How to Export Your Android Digital Wellbeing Screen Time Data](https://dsgreen.io/insights/android-digital-wellbeing-export)

---

⭐ If you found this useful, please star the repository!
