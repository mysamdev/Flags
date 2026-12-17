# Flags Android 1.0.0
Package ir.masirad.flags, versionCode 1, min SDK 26, target SDK 35. Native Activity with a local WebView engine, not a PWA or remote-site wrapper. All learning content, 195 country draft records and 45 available SVG flags are bundled and work independently of the server. No INTERNET permission; external source links open the system browser on user gesture. Admin is web-only; offline levels use documented default configuration, not live sync. Offline app settings live in isolated WebView storage.
Build using the official Android SDK platform 35 and build-tools 35.0.0, JDK 17; set FLAGS_ANDROID_SDK, MASIRAD_KEYSTORE, MASIRAD_STOREPASS_FILE and optionally MASIRAD_KEY_ALIAS. Run bash android/build.sh. Never commit signing key, password file or build output. Release APKs must use the same authorized key and increment versionCode. Existing signed apps cannot silently migrate to this publisher key. A shared key is a publisher identity, not a wildcard SSL certificate; separate app keys reduce compromise blast radius. Back up the key and password securely offline before relying on it for updates. APK verification is not a real-device installation test.

## Publisher certificate
Subject CN=masirad.ir, O=Masirad; RSA 3072; validity 2026-12-16 to 2126-12-17. SHA-256 fingerprint: 46:6F:0A:45:2B:68:C2:F3:54:5F:1C:B0:2F:61:BB:CD:45:DC:E7:27:3E:CA:49:C7:DA:95:43:F0:70:B2:78:4B. Only the public certificate is checked into source. Private signing material is stored outside the repository in a root-restricted directory; it has not been backed up off-host. Establish an encrypted offline backup under the owner's control. No existing app signing identity was changed.

## Validation and release
APK v2/v3 signature and zipalign verified; target API 35, min API 26; no requested permissions. Run tests/android_assets.py with Playwright for offline-bundle browser regression. Physical Android/WebView installation and upgrade are not yet tested. Distribution: GitHub android-v1.0.0 release and https://masirad.ir/downloads/Flags-Android-1.0.0.apk . The web and PWA versions remain unchanged.

## Android 1.0.1
VersionCode 2, game 0.3.3, same package and publisher. Bilingual country names and About dialog adapted from mysam-ai vps-web-engineering, web-dialog-dismissal, persian-rtl-ui, web-pwa-android-release and RiaziBaz about.js reference. Build metadata uses source commit/branch injected at build time (unknown if absent). About links open external browser; no INTERNET permission. Domain flags.masirad.ir.

## Android 1.1.0
VersionCode 4, game 0.4.0, fully bundled interactive atlas and bilingual existing catalogue values. Natural Earth map source in docs/atlas-source.json. No network permission. Real-device upgrade remains a separate test.

## Android 1.2.0
VersionCode 5, game engine 0.6.0; offline Globe and flat map, paint and map quiz. Local D3 libraries and notices bundled. Browser-only color export hidden in Android. Actual device installation/upgrade remains separate.

## Android 1.3.0
Build 6; 194 flags, local study progress and Globe quiz selection fix. Same publisher identity. Physical device verification pending.

## Android 1.3.1
Build 7; both Oman variants offline. Educational display; commercial clearance in Oman not established.

## Android 1.4.0
Build 8, six offline geography layers (88 features), bilingual feature picker, both atlas views. Natural Earth and Wikidata sources; no terrain.

## Android 1.5.0
Build 9; 284 selected cities and geography quiz with seven topics, offline. Same signer; physical installation untested.

## Android 1.6.0
Build 10; optional illustrated atlas and decorative motion. Offline original SVG pictograms; no new permissions. Physical device test pending.

## Android 1.7.0
Build 11; Ranked bilingual search including capitals and native names, keyboard navigation and feature filter. Physical device test pending.

## Android 1.8.0
Build 12; Local country bookmarks and educational review lists for saved, studied and remaining countries. Physical device test pending.

## Android 1.9.0
Build 13; Optional TV-friendly layout, directional focus, native inputs and map keys, Back behavior; independent Android TV APK not included. Physical device test pending.

## Android 1.10.0
Build 14; Portable local atlas backup and validated restore; explicit confirmation, schema allowlist and release verification documentation. Physical device test pending.

## Android 1.11.0
Build 15; Selected city facts for 178 additional countries, per-field source provenance and visible draft coverage. Physical device test pending.

## Android 1.12.0
Build 16; Local correct and incorrect answer counts and priority practice list. Physical device test pending.

## Android 1.13.0
Build 17; Three bilingual home tabs, three SVG activity cards per tab and direct launch of existing learning games. Physical device test pending.

## Android 1.14.0
Build 18; Separate historical-flag library and quiz using the three documented Afghanistan and Oman designs. Physical device test pending.

## Android 1.15.0
Build 19; Learning hub return navigation and offline regression; eliminate redundant flat and globe geometry path writes. Physical device test pending.

## Android 1.16.0
Build 20; Dedicated learning routes with one active workspace, home navigation, browser Back and offline country-specific links. Android source only. Physical device test pending.
