"""Round-3 icons: each part is one module with three different designs drawn entirely in code (see kit.py for the rules)."""
from . import archiver, folder, folder_open, help, terminal

REGISTRY = {"archiver": archiver, "folder": folder, "folder-open": folder_open, "help": help, "terminal": terminal}

# Round 4 (2026-11-13): the Apps category, drawn to docs/ICON-DESIGN-GUIDE.md
from . import (calculator, file_manager, system_info, wallet, text_editor, log_viewer, remote_desktop, partitions,
               system_monitor, scanner, screenshot)
REGISTRY.update({"calculator": calculator, "file-manager": file_manager, "system-info": system_info, "wallet": wallet,
                 "text-editor": text_editor, "log-viewer": log_viewer, "remote-desktop": remote_desktop,
                 "partitions": partitions, "system-monitor": system_monitor, "scanner": scanner, "screenshot": screenshot})

# Round 4 (2026-11-13): the Dialogs category (Atelier group "actions"), drawn to docs/ICON-DESIGN-GUIDE.md
from . import dialog_error, dialog_warning, dialog_information, media_eject
REGISTRY.update({"dialog-error": dialog_error, "dialog-warning": dialog_warning, "dialog-information": dialog_information,
                 "media-eject": media_eject})

# Round 5 (2026-11-13): the Devices category, drawn to docs/ICON-DESIGN-GUIDE.md (shared device parts in devkit.py)
from . import (computer, laptop, video_display, drive_harddisk, drive_harddisk_system, drive_harddisk_usb, drive_external,
               drive_optical, drive_removable, media_flash, media_optical)
REGISTRY.update({"computer": computer, "laptop": laptop, "video-display": video_display, "drive-harddisk": drive_harddisk,
                 "drive-harddisk-system": drive_harddisk_system, "drive-harddisk-usb": drive_harddisk_usb,
                 "drive-external": drive_external, "drive-optical": drive_optical, "drive-removable": drive_removable,
                 "media-flash": media_flash, "media-optical": media_optical})

# KDE inventory (2026-11-24, batch PK): parts KDE asks for beyond Mountain Lion (docs/KDE-ICON-INVENTORY.md)
from . import recent_files
REGISTRY.update({"recent-files": recent_files})
from . import recent_locations
REGISTRY.update({"recent-locations": recent_locations})
from . import folder_root
REGISTRY.update({"folder-root": folder_root})
from . import document_viewer
REGISTRY.update({"document-viewer": document_viewer})
from . import image_viewer
REGISTRY.update({"image-viewer": image_viewer})
from . import music_player
REGISTRY.update({"music-player": music_player})
from . import discover
REGISTRY.update({"discover": discover})
from . import find_files
REGISTRY.update({"find-files": find_files})
from . import video_editor
REGISTRY.update({"video-editor": video_editor})
from . import paint
REGISTRY.update({"paint": paint})
from . import kdeconnect
REGISTRY.update({"kdeconnect": kdeconnect})
from . import filelight
REGISTRY.update({"filelight": filelight})
from . import emoji
REGISTRY.update({"emoji": emoji})
from . import character_map
REGISTRY.update({"character-map": character_map})
from . import bug_report
REGISTRY.update({"bug-report": bug_report})
from . import firewall
REGISTRY.update({"firewall": firewall})
from . import desktop_sharing
REGISTRY.update({"desktop-sharing": desktop_sharing})
from . import menu_editor
REGISTRY.update({"menu-editor": menu_editor})
from . import debug_settings
REGISTRY.update({"debug-settings": debug_settings})
from . import mahjongg
REGISTRY.update({"mahjongg": mahjongg})
from . import mines
REGISTRY.update({"mines": mines})
from . import qr_scanner
REGISTRY.update({"qr-scanner": qr_scanner})
from . import folder_favorites
REGISTRY.update({"folder-favorites": folder_favorites})
from . import folder_cloud
REGISTRY.update({"folder-cloud": folder_cloud})
from . import folder_encrypted
REGISTRY.update({"folder-encrypted": folder_encrypted})
from . import folder_temp
REGISTRY.update({"folder-temp": folder_temp})
from . import folder_games
REGISTRY.update({"folder-games": folder_games})
from . import folder_mail
REGISTRY.update({"folder-mail": folder_mail})
from . import folder_git
REGISTRY.update({"folder-git": folder_git})
from . import spreadsheet
REGISTRY.update({"spreadsheet": spreadsheet})
from . import word_document
REGISTRY.update({"word-document": word_document})
from . import presentation
REGISTRY.update({"presentation": presentation})
from . import drawing
REGISTRY.update({"drawing": drawing})
from . import formula
REGISTRY.update({"formula": formula})
from . import database
REGISTRY.update({"database": database})
from . import ebook
REGISTRY.update({"ebook": ebook})
from . import certificate
REGISTRY.update({"certificate": certificate})
from . import email
REGISTRY.update({"email": email})
from . import feed
REGISTRY.update({"feed": feed})
from . import source_code
REGISTRY.update({"source-code": source_code})
from . import package
REGISTRY.update({"package": package})
from . import launcher
REGISTRY.update({"launcher": launcher})
from . import game_rom
REGISTRY.update({"game-rom": game_rom})
from . import subtitle
REGISTRY.update({"subtitle": subtitle})
from . import download_file
REGISTRY.update({"download-file": download_file})
from . import app_document
REGISTRY.update({"app-document": app_document})
from . import media_content
REGISTRY.update({"media-content": media_content})
from . import special_file
REGISTRY.update({"special-file": special_file})
from . import sound_card
REGISTRY.update({"sound-card": sound_card})
from . import headphones
REGISTRY.update({"headphones": headphones})
from . import headset
REGISTRY.update({"headset": headset})
from . import microphone
REGISTRY.update({"microphone": microphone})
from . import speakers
REGISTRY.update({"speakers": speakers})
from . import battery
REGISTRY.update({"battery": battery})
from . import camera_photo
REGISTRY.update({"camera-photo": camera_photo})
from . import camera_video
REGISTRY.update({"camera-video": camera_video})
from . import camera_web
REGISTRY.update({"camera-web": camera_web})
from . import cpu
REGISTRY.update({"cpu": cpu})
from . import memory
REGISTRY.update({"memory": memory})
from . import printer
REGISTRY.update({"printer": printer})
from . import phone
REGISTRY.update({"phone": phone})
from . import tablet
REGISTRY.update({"tablet": tablet})
from . import gamepad
REGISTRY.update({"gamepad": gamepad})
from . import keyboard
REGISTRY.update({"keyboard": keyboard})
from . import mouse
REGISTRY.update({"mouse": mouse})
from . import drawing_tablet
REGISTRY.update({"drawing-tablet": drawing_tablet})
from . import touchpad
REGISTRY.update({"touchpad": touchpad})
from . import touchscreen
REGISTRY.update({"touchscreen": touchscreen})
from . import tv_remote
REGISTRY.update({"tv-remote": tv_remote})
from . import media_player
REGISTRY.update({"media-player": media_player})
from . import network_card
REGISTRY.update({"network-card": network_card})
from . import network_socket
REGISTRY.update({"network-socket": network_socket})
from . import device_scanner
REGISTRY.update({"device-scanner": device_scanner})
from . import tv
REGISTRY.update({"tv": tv})
from . import drive_encrypted
REGISTRY.update({"drive-encrypted": drive_encrypted})
from . import drive_multidisk
REGISTRY.update({"drive-multidisk": drive_multidisk})
from . import drive_partition
REGISTRY.update({"drive-partition": drive_partition})
from . import sim_card
REGISTRY.update({"sim-card": sim_card})
from . import media_recordable
REGISTRY.update({"media-recordable": media_recordable})
from . import emblems
REGISTRY.update({"emblems": emblems})
from . import dialog_question
REGISTRY.update({"dialog-question": dialog_question})
from . import dialog_positive
REGISTRY.update({"dialog-positive": dialog_positive})
from . import dialog_password
REGISTRY.update({"dialog-password": dialog_password})
from . import security_high
REGISTRY.update({"security-high": security_high})
from . import security_medium
REGISTRY.update({"security-medium": security_medium})
from . import security_low
REGISTRY.update({"security-low": security_low})
from . import image_missing
REGISTRY.update({"image-missing": image_missing})
from . import printer_error
REGISTRY.update({"printer-error": printer_error})
from . import widget_ksysguardd
REGISTRY.update({"widget-ksysguardd": widget_ksysguardd})
from . import widget_folder
REGISTRY.update({"widget-folder": widget_folder})
from . import widget_pager
REGISTRY.update({"widget-pager": widget_pager})
from . import cat_accessories
REGISTRY.update({"cat-accessories": cat_accessories})
from . import cat_development
REGISTRY.update({"cat-development": cat_development})
from . import cat_education
REGISTRY.update({"cat-education": cat_education})
from . import cat_education_language
REGISTRY.update({"cat-education-language": cat_education_language})
from . import cat_education_mathematics
REGISTRY.update({"cat-education-mathematics": cat_education_mathematics})
from . import cat_education_science
REGISTRY.update({"cat-education-science": cat_education_science})
from . import cat_engineering
REGISTRY.update({"cat-engineering": cat_engineering})
from . import cat_games
REGISTRY.update({"cat-games": cat_games})
from . import cat_internet
REGISTRY.update({"cat-internet": cat_internet})
from . import cat_multimedia
REGISTRY.update({"cat-multimedia": cat_multimedia})
from . import cat_network
REGISTRY.update({"cat-network": cat_network})
from . import cat_office
REGISTRY.update({"cat-office": cat_office})
from . import cat_other
REGISTRY.update({"cat-other": cat_other})
from . import cat_science
REGISTRY.update({"cat-science": cat_science})
from . import cat_system
REGISTRY.update({"cat-system": cat_system})
from . import cat_utilities
REGISTRY.update({"cat-utilities": cat_utilities})
from . import set_applications_all
REGISTRY.update({"set-applications-all": set_applications_all})
from . import set_krunner
REGISTRY.update({"set-krunner": set_krunner})
from . import set_ktip
REGISTRY.update({"set-ktip": set_ktip})
from . import set_plasma_search
REGISTRY.update({"set-plasma-search": set_plasma_search})
from . import set_desktop_activities
REGISTRY.update({"set-desktop-activities": set_desktop_activities})
from . import set_desktop_animations
REGISTRY.update({"set-desktop-animations": set_desktop_animations})
from . import set_desktop_baloo
REGISTRY.update({"set-desktop-baloo": set_desktop_baloo})
from . import set_desktop_color
REGISTRY.update({"set-desktop-color": set_desktop_color})
from . import set_desktop_cursors
REGISTRY.update({"set-desktop-cursors": set_desktop_cursors})
from . import set_desktop_default_applications
REGISTRY.update({"set-desktop-default-applications": set_desktop_default_applications})
from . import set_desktop_display_randr
REGISTRY.update({"set-desktop-display-randr": set_desktop_display_randr})
from . import set_desktop_effects
REGISTRY.update({"set-desktop-effects": set_desktop_effects})
from . import set_desktop_feedback
REGISTRY.update({"set-desktop-feedback": set_desktop_feedback})
from . import set_desktop_filetype_association
REGISTRY.update({"set-desktop-filetype-association": set_desktop_filetype_association})
from . import set_desktop_font
REGISTRY.update({"set-desktop-font": set_desktop_font})
from . import set_desktop_font_installer
REGISTRY.update({"set-desktop-font-installer": set_desktop_font_installer})
from . import set_desktop_gaming
REGISTRY.update({"set-desktop-gaming": set_desktop_gaming})
from . import set_desktop_icons
REGISTRY.update({"set-desktop-icons": set_desktop_icons})
from . import set_desktop_keyboard_shortcut
REGISTRY.update({"set-desktop-keyboard-shortcut": set_desktop_keyboard_shortcut})
from . import set_desktop_multimedia
REGISTRY.update({"set-desktop-multimedia": set_desktop_multimedia})
from . import set_desktop_peripherals
REGISTRY.update({"set-desktop-peripherals": set_desktop_peripherals})
from . import set_desktop_plasma_theme
REGISTRY.update({"set-desktop-plasma-theme": set_desktop_plasma_theme})
from . import set_desktop_tablet
REGISTRY.update({"set-desktop-tablet": set_desktop_tablet})
from . import set_desktop_theme_applications
REGISTRY.update({"set-desktop-theme-applications": set_desktop_theme_applications})
from . import set_desktop_theme_global
REGISTRY.update({"set-desktop-theme-global": set_desktop_theme_global})
from . import set_desktop_theme_windowdecorations
REGISTRY.update({"set-desktop-theme-windowdecorations": set_desktop_theme_windowdecorations})
from . import set_desktop_thunderbolt
REGISTRY.update({"set-desktop-thunderbolt": set_desktop_thunderbolt})
from . import set_desktop_touchscreen
REGISTRY.update({"set-desktop-touchscreen": set_desktop_touchscreen})
from . import set_desktop_user_password
REGISTRY.update({"set-desktop-user-password": set_desktop_user_password})
from . import set_desktop_virtual
REGISTRY.update({"set-desktop-virtual": set_desktop_virtual})
from . import set_online_accounts
REGISTRY.update({"set-online-accounts": set_online_accounts})
from . import set_security
REGISTRY.update({"set-security": set_security})
from . import set_smart_status
REGISTRY.update({"set-smart-status": set_smart_status})
from . import set_sys_disks
REGISTRY.update({"set-sys-disks": set_sys_disks})
from . import set_sys_login
REGISTRY.update({"set-sys-login": set_sys_login})
from . import set_sys_network_proxy
REGISTRY.update({"set-sys-network-proxy": set_sys_network_proxy})
from . import set_sys_session_services
REGISTRY.update({"set-sys-session-services": set_sys_session_services})
from . import set_sys_splash
REGISTRY.update({"set-sys-splash": set_sys_splash})
from . import set_sys_tabbox
REGISTRY.update({"set-sys-tabbox": set_sys_tabbox})
from . import set_sys_users
REGISTRY.update({"set-sys-users": set_sys_users})
from . import set_sys_windows
REGISTRY.update({"set-sys-windows": set_sys_windows})
from . import set_sys_windows_actions
REGISTRY.update({"set-sys-windows-actions": set_sys_windows_actions})
from . import set_web_browser_shortcuts
REGISTRY.update({"set-web-browser-shortcuts": set_web_browser_shortcuts})
from . import set_sys_log_out
REGISTRY.update({"set-sys-log-out": set_sys_log_out})
from . import set_sys_run
REGISTRY.update({"set-sys-run": set_sys_run})
from . import set_sys_software_update
REGISTRY.update({"set-sys-software-update": set_sys_software_update})
from . import set_xorg
REGISTRY.update({"set-xorg": set_xorg})

# Round AC IC1 (2026-11-25): Mountain Lion special folders on the approved manila folder (placekit.py, placeobj.py)
from . import folder_applications, folder_burn, folder_desktop, folder_development, folder_documents, folder_download, folder_locked, folder_music, folder_network, folder_pictures, folder_publicshare, folder_remote, folder_saved_search, folder_smart, folder_templates, folder_videos, user_home
REGISTRY.update({"folder-applications": folder_applications, "folder-burn": folder_burn, "folder-desktop": folder_desktop, "folder-development": folder_development, "folder-documents": folder_documents, "folder-download": folder_download, "folder-locked": folder_locked, "folder-music": folder_music, "folder-network": folder_network, "folder-pictures": folder_pictures, "folder-publicshare": folder_publicshare, "folder-remote": folder_remote, "folder-saved-search": folder_saved_search, "folder-smart": folder_smart, "folder-templates": folder_templates, "folder-videos": folder_videos, "user-home": user_home})
from . import trash, trash_full
REGISTRY.update({"trash": trash, "trash-full": trash_full})
from . import network_server, network_workgroup
REGISTRY.update({"network-server": network_server, "network-workgroup": network_workgroup})

# Round AC IC2 (2026-11-25): the Mountain Lion file types redrawn as objects (design a = the printed page, one set with KDE's)
from . import archive
REGISTRY.update({"archive": archive})
from . import video
REGISTRY.update({"video": video})
from . import calendar
REGISTRY.update({"calendar": calendar})
from . import link
REGISTRY.update({"link": link})
from . import disk_image, executable, shell_script, pdf
REGISTRY.update({"disk-image": disk_image, "executable": executable, "shell-script": shell_script, "pdf": pdf})
from . import postscript, font, audio, image
REGISTRY.update({"postscript": postscript, "font": font, "audio": audio, "image": image})
from . import vector_image, layered_image, text, rich_text
REGISTRY.update({"vector-image": vector_image, "layered-image": layered_image, "text": text, "rich-text": rich_text})
from . import log, html, contact, unknown
REGISTRY.update({"log": log, "html": html, "contact": contact, "unknown": unknown})
from . import launchpad
REGISTRY.update({"launchpad": launchpad})
from . import search
REGISTRY.update({"search": search})
from . import settings
REGISTRY.update({"settings": settings})
from . import pref_accessibility, pref_display, pref_keyboard
REGISTRY.update({"pref-accessibility": pref_accessibility, "pref-display": pref_display, "pref-keyboard": pref_keyboard})
from . import pref_locale, pref_mouse, pref_notification
REGISTRY.update({"pref-locale": pref_locale, "pref-mouse": pref_mouse, "pref-notification": pref_notification})
from . import pref_search, pref_sound, pref_theme
REGISTRY.update({"pref-search": pref_search, "pref-sound": pref_sound, "pref-theme": pref_theme})
from . import pref_touchpad, pref_user, pref_wallpaper
REGISTRY.update({"pref-touchpad": pref_touchpad, "pref-user": pref_user, "pref-wallpaper": pref_wallpaper})
from . import pref_printer, pref_bluetooth, pref_network
REGISTRY.update({"pref-printer": pref_printer, "pref-bluetooth": pref_bluetooth, "pref-network": pref_network})
from . import pref_power, pref_time
REGISTRY.update({"pref-power": pref_power, "pref-time": pref_time})
