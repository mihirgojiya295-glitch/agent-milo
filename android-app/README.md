# Agent Milo — Android App

Clean Muse-style chat interface — round Milo avatar in the header and beside every reply, soft message bubbles, horizontally scrolling suggestion chips, and a floating pill input bar with mic + send buttons for **Agent Milo**: Hindi / English / Hinglish / Gujarati chat, code generator (copy + download), image maker (PNG), and animated video maker — bundled inside the app, so it works **offline, with no account**.

> Honest note: Milo's built-in brain is a small offline knowledge/code system, not a cloud LLM like Muse. Connect your own LLM API / Ollama endpoint in the Python version (`../README.md`) for full AI answers. No fake claims.

## Install (APK)
If `agent-milo.apk` is present in the release/zip: copy it to your Android phone, tap it, allow “install from this source”, install. Android 7.0+ (API 24+).

## Build it yourself (Android Studio)
1. Install Android Studio (includes JDK 17 + Android SDK 34).
2. Open this `android-app/` folder → let Gradle sync.
3. Run ▶ on a phone/emulator, or **Build → Build APK(s)**.
   Command line: `./gradlew assembleDebug` → `app/build/outputs/apk/debug/app-debug.apk`

## How it works
`MainActivity.java` is a native shell (teal status bar, progress bar, back-button + rotation handling, mic permission for voice input) hosting the complete Milo experience from `app/src/main/assets/milo.html` — the same offline app as `../agent-milo.html`. Update that one asset to update the app.

Package: `com.mihirgojiya.agentmilo` · Version 1.0 · minSdk 24 · targetSdk 34
