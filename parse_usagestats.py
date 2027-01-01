#!/usr/bin/env python3
"""
Parse Android usagestats dump and extract screen time data

This script parses the text output from 'adb shell dumpsys usagestats' 
and generates a summary of app usage statistics.

Usage:
    python parse_usagestats.py [input_file] [--year YEAR]

Arguments:
    input_file: Path to the dumpsys output file (default: usagestats_full.txt)
    --year: Filter results to a specific year (optional)

Example:
    python parse_usagestats.py usagestats_full.txt --year 2025

Author: David Green
Repository: https://github.com/dgreen85/android-usagestats-parser
License: MIT
"""

import re
import csv
import sys
import argparse
from datetime import datetime
from collections import defaultdict


def parse_time_duration(time_str):
    """
    Convert time string to total minutes.
    
    Args:
        time_str: Time in format 'H:MM:SS' or 'MM:SS'
        
    Returns:
        float: Total minutes
    """
    parts = time_str.split(':')
    if len(parts) == 3:  # H:MM:SS
        hours, minutes, seconds = map(int, parts)
        return hours * 60 + minutes + seconds / 60
    elif len(parts) == 2:  # MM:SS
        minutes, seconds = map(int, parts)
        return minutes + seconds / 60
    return 0


def get_app_friendly_name(package_name):
    """
    Convert Android package name to a human-readable app name.
    
    This function attempts to provide friendly names for common apps.
    For unknown apps, it extracts the last component of the package name.
    
    Args:
        package_name: Android package identifier (e.g., 'com.google.android.youtube')
        
    Returns:
        str: Human-readable app name
    """
    # Common app mappings - feel free to extend this!
    name_map = {
        # Google apps
        'com.android.chrome': 'Chrome',
        'com.google.android.youtube': 'YouTube',
        'com.google.android.gm': 'Gmail',
        'com.google.android.apps.photos': 'Google Photos',
        'com.google.android.apps.messaging': 'Google Messages',
        'com.google.android.apps.googlevoice': 'Google Voice',
        'com.google.android.gms': 'Google Play Services',
        'com.android.vending': 'Google Play Store',
        'com.google.android.apps.maps': 'Google Maps',
        'com.google.android.calendar': 'Google Calendar',
        'com.google.android.googlequicksearchbox': 'Google',
        'com.google.android.apps.bard': 'Google Gemini',
        'com.google.android.apps.books': 'Google Play Books',
        'com.google.android.apps.docs': 'Google Drive',
        'com.google.android.apps.docs.editors.docs': 'Google Docs',
        'com.google.android.apps.docs.editors.sheets': 'Google Sheets',
        'com.google.android.apps.subscriptions.red': 'Google One',
        'com.google.android.apps.tachyon': 'Google Meet',
        'com.google.android.apps.translate': 'Google Translate',
        'com.google.android.apps.wellbeing': 'Digital Wellbeing',
        'com.google.android.apps.safetyhub': 'Personal Safety',
        'com.google.android.inputmethod.latin': 'Gboard',
        'com.google.android.apps.antigravity': 'Google Antigravity',
        'com.google.android.apps.labs.whisk': 'Google Flow',
        
        # Social media
        'com.facebook.katana': 'Facebook',
        'com.instagram.android': 'Instagram',
        'com.twitter.android': 'Twitter/X',
        'com.zhiliaoapp.musically': 'TikTok',
        'com.reddit.frontpage': 'Reddit',
        'com.snapchat.android': 'Snapchat',
        'com.linkedin.android': 'LinkedIn',
        'com.facebook.pages.app': 'Meta Business Suite',
        'com.facebook.appmanager': 'Meta App Manager',
        
        # Communication
        'org.thoughtcrime.securesms': 'Signal',
        'com.whatsapp': 'WhatsApp',
        'com.whatsapp.w4b': 'WhatsApp Business',
        'com.discord': 'Discord',
        'com.microsoft.teams': 'Microsoft Teams',
        'us.zoom.videomeetings': 'Zoom',
        'com.slack': 'Slack',
        'com.facebook.orca': 'Messenger',
        'org.telegram.messenger': 'Telegram',
        'com.trianguloy.openInWhatsapp': 'Click to Chat',
        
        # Entertainment
        'com.spotify.music': 'Spotify',
        'com.netflix.mediaclient': 'Netflix',
        'com.hulu.plus': 'Hulu',
        'com.amazon.avod.thirdpartyclient': 'Prime Video',
        
        # Productivity
        'com.microsoft.office.outlook': 'Outlook',
        'com.microsoft.office.word': 'Word',
        'com.microsoft.office.excel': 'Excel',
        'com.microsoft.skydrive': 'Microsoft OneDrive',
        'com.microsoft.appmanager': 'Link to Windows',
        'com.azure.authenticator': 'Microsoft Authenticator',
        'com.notion.id': 'Notion',
        'com.todoist': 'Todoist',
        'com.openai.chatgpt': 'ChatGPT',
        'com.intsig.camscanner': 'CamScanner',
        'cc.forestapp': 'Forest',
        'org.isoron.uhabits': 'Loop Habit Tracker',
        'advanced.scientific.calculator.calc991.plus': 'Scientific Calculator Plus 991',
        'com.mondallabs.clarity': 'Clarity - Semester Organizer',
        
        # Education
        'com.nextive.karigoripathsala': 'Karigori Pathshala',
        'com.soslearning.softmax': 'Softmax Online School',
        
        # Utilities & Media
        'app.alextran.immich': 'Immich',
        'org.localsend.localsend_app': 'LocalSend',
        'ru.zdevs.zarchiver': 'ZArchiver',
        'com.internet.speed.meter.lite': 'Internet Speed Meter Lite',
        'free.vpn.unblock.proxy.turbovpn.lite': 'Turbo VPN Lite',
        
        # Games
        'com.maleo.bussimulatorid': 'Bus Simulator Indonesia',
        'com.lovoracards.couplequestion': 'Lovora: Couple Games & Widgets',
        
        # Finance & Regional
        'com.bKash.customerapp': 'bKash',
        'com.bikroy': 'Bikroy',
        'com.portonics.mygp': 'MyGP',
        'com.bd.rapidpass.app': 'Rapid Pass',
        'com.redotpay': 'RedotPay',
        'com.opus_bd.lostandfound': 'Online GD',
        
        # Android system apps
        'android': 'Android System',
        'com.android.bluetooth': 'Bluetooth',
        'com.android.camera': 'Camera',
        'com.android.certinstaller': 'Certificate Installer',
        'com.android.contacts': 'Contacts',
        'com.android.deskclock': 'Clock',
        'com.android.egg': 'Android Easter Egg',
        'com.android.htmlviewer': 'HTML Viewer',
        'com.android.incallui': 'In-Call UI',
        'com.android.intentresolver': 'Intent Resolver',
        'com.android.phone': 'Phone',
        'com.android.printspooler': 'Print Spooler',
        'com.android.providers.downloads.ui': 'Downloads',
        'com.android.provision': 'Device Setup',
        'com.android.server.telecom': 'Phone Services',
        'com.android.settings': 'Settings',
        'com.android.soundrecorder': 'Sound Recorder',
        'com.android.systemui': 'System UI',
        'com.android.vpndialogs': 'VPN Dialogs',
        'com.google.android.captiveportallogin': 'Captive Portal Login',
        'com.google.android.documentsui': 'Files',
        'com.google.android.packageinstaller': 'Package Installer',
        'com.google.android.permissioncontroller': 'Permission Controller',
        'com.google.android.photopicker': 'Photo Picker',
        'com.google.android.providers.media.module': 'Media Storage',
        'com.google.android.setupwizard': 'Android Setup',
        'com.google.android.apps.restore': 'Android Switch',
        'com.google.android.apps.setupwizard.searchselector': 'Search Engine Selector',
        
        # Xiaomi / MIUI system apps
        'com.android.thememanager': 'Xiaomi Themes',
        'com.android.updater': 'Xiaomi Updater',
        'cn.wps.xiaomi.abroad.lite': 'Mi Doc Viewer',
        'com.mi.android.globalFileexplorer': 'Xiaomi File Manager',
        'com.mi.appfinder': 'Xiaomi App Finder',
        'com.mi.globalminusscreen': 'Xiaomi App Vault',
        'com.mi.healthglobal': 'Mi Fitness',
        'com.milink.service': 'Xiaomi Interconnectivity',
        'com.miui.android.fashiongallery': 'Xiaomi Wallpaper Carousel',
        'com.miui.aod': 'Xiaomi Always-On Display',
        'com.miui.bugreport': 'Xiaomi Feedback',
        'com.miui.calculator': 'Xiaomi Calculator',
        'com.miui.cleaner': 'Xiaomi Cleaner',
        'com.miui.cloudbackup': 'Xiaomi Cloud Backup',
        'com.miui.cloudservice': 'Xiaomi Cloud',
        'com.miui.compass': 'Xiaomi Compass',
        'com.miui.extraphoto': 'Xiaomi Bokeh',
        'com.miui.gallery': 'Xiaomi Gallery',
        'com.miui.global.packageinstaller': 'Xiaomi Package Installer',
        'com.miui.home': 'Xiaomi System Launcher',
        'com.miui.mediaeditor': 'Xiaomi Media Editor',
        'com.miui.mediaviewer': 'Xiaomi Media Viewer',
        'com.miui.misound': 'Xiaomi Sound',
        'com.miui.notes': 'Xiaomi Notes',
        'com.miui.notification': 'Xiaomi Notifications',
        'com.miui.player': 'Xiaomi Music',
        'com.miui.screenrecorder': 'Xiaomi Screen Recorder',
        'com.miui.screenshot': 'Xiaomi Screenshot',
        'com.miui.securityadd': 'Xiaomi Security Components',
        'com.miui.securitycenter': 'Xiaomi Security',
        'com.miui.securitycore': 'Xiaomi Security Core',
        'com.miui.thirdappassistant': 'Xiaomi Third-Party App Assistant',
        'com.miui.weather2': 'Xiaomi Weather',
        'com.xiaomi.account': 'Xiaomi Account',
        'com.xiaomi.bluetooth': 'Xiaomi Bluetooth',
        'com.xiaomi.calendar': 'Xiaomi Calendar',
        'com.xiaomi.discover': 'Xiaomi System Apps Updater',
        'com.xiaomi.glgm': 'Xiaomi Game Center',
        'com.xiaomi.midrop': 'ShareMe',
        'com.xiaomi.mipicks': 'Xiaomi GetApps',
        'com.xiaomi.misettings': 'Xiaomi Settings',
        'com.xiaomi.scanner': 'Xiaomi Scanner',
        'com.xiaomi.simactivate.service': 'Xiaomi SIM Activation Service',
        'miui.systemui.plugin': 'Xiaomi System UI Plug-in',
        
        # Samsung system apps
        'com.samsung.android.messaging': 'Samsung Messages',
        'com.sec.android.app.launcher': 'Samsung Launcher',
        'com.sec.android.gallery3d': 'Samsung Gallery',
    }
    
    if package_name in name_map:
        return name_map[package_name]
    
    # Extract from package name: com.company.appname -> Appname
    parts = package_name.split('.')
    if len(parts) >= 3:
        return parts[-1].title()
    return package_name


def parse_usagestats_file(filename, filter_year=None):
    """
    Parse the usagestats dump file and extract app usage data.
    
    Args:
        filename: Path to the dumpsys usagestats output file
        filter_year: Optional year to filter results (e.g., 2025)
        
    Returns:
        dict: Dictionary of package names to usage data
    """
    apps = {}
    
    # Pattern to match package lines with usage data
    pattern = r'package=(\S+)\s+totalTimeUsed="([^"]+)"\s+lastTimeUsed="([^"]+)"\s+totalTimeVisible="([^"]+)".*?appLaunchCount=(\d+)'
    
    with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    matches = re.findall(pattern, content)
    
    for match in matches:
        package_name = match[0]
        total_time_used = match[1]
        last_time_used = match[2]
        total_time_visible = match[3]
        app_launch_count = int(match[4])
        
        # Skip apps with no usage
        if total_time_used == "00:00" and total_time_visible == "00:00":
            continue
        
        # Parse times
        time_used_minutes = parse_time_duration(total_time_used)
        time_visible_minutes = parse_time_duration(total_time_visible)
        
        # Check year filter
        include_app = True
        if filter_year:
            try:
                if last_time_used and str(filter_year) in last_time_used:
                    include_app = True
                elif last_time_used == "1969-12-31 19:00:00":
                    # Epoch time, skip
                    include_app = False
                else:
                    include_app = False
            except:
                include_app = False
        
        if include_app:
            apps[package_name] = {
                'total_time_used_min': time_used_minutes,
                'total_time_visible_min': time_visible_minutes,
                'last_used': last_time_used,
                'launch_count': app_launch_count,
            }
    
    return apps


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Parse Android usagestats dump and extract screen time data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python parse_usagestats.py usagestats_full.txt
  python parse_usagestats.py usagestats_full.txt --year 2025
  
For more information, visit:
https://github.com/dgreen86/android-usagestats-parser
        """
    )
    
    parser.add_argument(
        'input_file',
        nargs='?',
        default='usagestats_full.txt',
        help='Path to dumpsys usagestats output file (default: usagestats_full.txt)'
    )
    
    parser.add_argument(
        '--year',
        type=int,
        help='Filter results to a specific year (e.g., 2025)'
    )
    
    args = parser.parse_args()
    
    # Parse the file
    print("Parsing Android Usage Stats...")
    if args.year:
        print(f"Filtering to year: {args.year}")
    print("=" * 70)
    
    try:
        apps = parse_usagestats_file(args.input_file, args.year)
    except FileNotFoundError:
        print(f"Error: File '{args.input_file}' not found.")
        print("\nMake sure you've run: adb shell dumpsys usagestats > usagestats_full.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Error parsing file: {e}")
        sys.exit(1)
    
    if not apps:
        print(f"\nNo apps found{' for year ' + str(args.year) if args.year else ''}.")
        print("The dump file may be empty or incorrectly formatted.")
        sys.exit(1)
    
    # Sort by total time used
    sorted_apps = sorted(apps.items(), 
                        key=lambda x: x[1]['total_time_visible_min'], 
                        reverse=True)
    
    # Calculate totals
    total_screen_time_min = sum(app['total_time_visible_min'] for app in apps.values())
    total_screen_time_hours = total_screen_time_min / 60
    
    # Print summary
    print(f"\nTotal apps: {len(apps)}")
    print(f"Total screen time (visible): {total_screen_time_hours:.1f} hours ({total_screen_time_min:.0f} minutes)")
    
    if args.year:
        # Calculate days in year (handle leap years)
        from calendar import isleap
        days_in_year = 366 if isleap(args.year) else 365
        print(f"Average per day (assuming full year): {total_screen_time_hours/days_in_year:.1f} hours")
    
    # Print top apps
    print("\n" + "=" * 70)
    print("TOP 30 APPS BY SCREEN TIME")
    print("=" * 70)
    print(f"{'Rank':<6}{'App':<35}{'Time (hrs)':<12}{'Launches':<10}")
    print("-" * 70)
    
    for i, (package, data) in enumerate(sorted_apps[:30], 1):
        app_name = get_app_friendly_name(package)
        hours = data['total_time_visible_min'] / 60
        print(f"{i:<6}{app_name[:34]:<35}{hours:<12.1f}{data['launch_count']:<10}")
    
    # Export to CSV
    output_filename = 'screen_time.csv'
    if args.year:
        output_filename = f'screen_time_{args.year}.csv'
    
    with open(output_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'Rank', 'App Name', 'Package Name', 
            'Time Used (minutes)', 'Time Visible (minutes)', 'Time Visible (hours)', 
            'Last Used', 'Launch Count'
        ])
        
        for i, (package, data) in enumerate(sorted_apps, 1):
            app_name = get_app_friendly_name(package)
            writer.writerow([
                i,
                app_name,
                package,
                f"{data['total_time_used_min']:.1f}",
                f"{data['total_time_visible_min']:.1f}",
                f"{data['total_time_visible_min']/60:.2f}",
                data['last_used'],
                data['launch_count']
            ])
    
    print("\n" + "=" * 70)
    print(f"✓ Full data exported to {output_filename}")
    print("=" * 70)


if __name__ == "__main__":
    main()
