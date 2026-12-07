# NoteSync

Sync Windows Notepad `.txt` notes live from a Windows laptop to an Android app over any Wi-Fi or cellular data using **Firebase**.

## Architecture

`Windows Notepad (.txt folder)` -> `Python Watcher (watchdog)` -> `Firebase` -> `Android App (Kotlin + Jetpack Compose)`

## Build Progress

- [x] Step 1: Python folder watcher script (`step1_watcher.py`)
- [ ] Step 2: Connect Python watcher to Firebase
- [ ] Step 3: Android app — connect to Firebase & show one note
- [ ] Step 4: Android app — notes list for multiple notes
- [ ] Step 5: Offline support & polish
- [ ] Step 6: Build APK & install on phone
- [ ] Step 7: Optional — read Notepad window directly without `Ctrl+S`
