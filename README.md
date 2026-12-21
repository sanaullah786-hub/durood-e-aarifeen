# Durood e Aarifeen (Android app)

Offline app: 18 durood (Arabic text), tap-to-count, round counter, 3 themes, font size control.

## APK banane ka tareeqa (GitHub Actions)
1. Is folder ko GitHub repo me push karein.
2. Repo -> Actions -> "Build Debug APK" -> Run workflow.
3. Complete hone par "Artifacts" se `Durood-e-Aarifeen-debug-apk` download karein.

## Local build
```
npm install
npx cap add android
npx cap sync android
cd android && ./gradlew assembleDebug
```
APK: `android/app/build/outputs/apk/debug/app-debug.apk`
