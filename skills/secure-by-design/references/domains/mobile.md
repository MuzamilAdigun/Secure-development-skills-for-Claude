# Mobile application security rules (iOS, Android, React Native, Flutter)

Read this file before writing or reviewing code, manifests, plists or build configuration that ships inside a mobile app (native iOS/Android, React Native, Flutter).
Each example shows one platform; the Rule sentence applies to all of them, and cross-platform code usually reaches the same platform APIs through its plugins (exception: Flutter sockets, see MOB-05).

### MOB-01 — Secure storage of secrets and tokens
[MASVS-STORAGE-1 · CWE-200]

**Rule:** Store credentials, session and refresh tokens and keys only in the platform secure store (iOS Keychain with a `ThisDeviceOnly` accessibility class; Android Keystore-backed storage), never in plaintext in AsyncStorage, `UserDefaults`, `SharedPreferences`, SQLite, files or the JS bundle. Jetpack `EncryptedSharedPreferences` is deprecated (security-crypto 1.1.0): in new Android code encrypt with an Android Keystore key (MOB-03) and persist only the ciphertext.

**Avoid:**
```js
import AsyncStorage from '@react-native-async-storage/async-storage';

await AsyncStorage.setItem('refreshToken', refreshToken); // unencrypted file, copied into backups
```

**Do:**
```js
import * as Keychain from 'react-native-keychain';

const service = 'com.example.app.session';
await Keychain.setGenericPassword('session', refreshToken, {
  service,
  accessible: Keychain.ACCESSIBLE.WHEN_UNLOCKED_THIS_DEVICE_ONLY,
});
const credentials = await Keychain.getGenericPassword({ service }); // { username, password } or false
// Expo: SecureStore.setItemAsync(key, value, { keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY })
```

**Verify:** Log in, then dump the app sandbox (`adb shell run-as <package>` on a debuggable build, a rooted emulator, or the iOS simulator container) and `grep -r` for the token value: no hit in `shared_prefs/`, `databases/`, `files/`, AsyncStorage or `Library/Preferences/*.plist`. Restore a device backup onto a second device: the session is not carried over.

### MOB-02 — No sensitive data in logs, backups, screenshots or clipboard
[MASVS-STORAGE-2 · MASVS-PLATFORM-3 · A09:2025 · CWE-200]

**Rule:** Never write credentials, tokens, personal or payment data to logs, analytics events, crash reports or notifications, and exclude the files that hold such data from backup and device transfer (Android: keep them in `noBackupFilesDir`, or exclude them in `dataExtractionRules` under both `<cloud-backup>` and `<device-transfer>`, plus `fullBackupContent` for Android 11 and lower; `android:allowBackup="false"` alone does not stop device-to-device transfer for apps targeting API 31+; iOS `isExcludedFromBackup`). On screens that display such data, block screenshots (Android `FLAG_SECURE`), hide app-switcher previews (iOS cover view in `sceneWillResignActive`) and flag clipboard content as sensitive (Android `ClipDescription.EXTRA_IS_SENSITIVE`; iOS `UIPasteboard` options `.localOnly` and `.expirationDate`).

**Avoid:**
```kotlin
Log.d("Auth", "login ok, token=$accessToken")                 // logcat, bug reports, crash SDKs
clipboard.setPrimaryClip(ClipData.newPlainText("code", otp))   // shown in the clipboard preview
// CardActivity sets no window flag: the card number lands in screenshots and the Recents thumbnail
```

**Do:**
```kotlin
Log.d("Auth", "login ok")                                      // the event only, no secret, no personal data
window.setFlags(WindowManager.LayoutParams.FLAG_SECURE,        // CardActivity.onCreate, before setContentView
    WindowManager.LayoutParams.FLAG_SECURE)
val clip = ClipData.newPlainText("code", otp).apply {
    description.extras = PersistableBundle().apply { putBoolean(ClipDescription.EXTRA_IS_SENSITIVE, true) }
}
clipboard.setPrimaryClip(clip)
```

**Verify:** Walk through login, payment and profile on a release build, then run `adb logcat -d | grep -iE "token|bearer|password|<test email>|<test card>"` (Console.app on iOS): no match. A screenshot or screen recording of a sensitive screen is refused or black on Android, and the iOS app-switcher card shows the cover view; a backup or device transfer does not contain the excluded files.

### MOB-03 — Platform cryptography, no hardcoded keys
[MASVS-CRYPTO-1 · MASVS-CRYPTO-2 · A04:2025]

**Rule:** Use only the platform cryptography (Android Keystore with JCA; iOS CryptoKit, Keychain and Secure Enclave) with authenticated encryption (AES-GCM or ChaCha20-Poly1305) and a fresh nonce per message; never a home-made algorithm, ECB, DES, MD5, SHA-1 or a constant IV. Generate keys on the device inside the keystore, or fetch them from the server after authentication; never hardcode a key, derive it from a constant, or commit it.

**Avoid:**
```kotlin
val key = SecretKeySpec("0123456789abcdef".toByteArray(), "AES")   // the key ships in every APK
val cipher = Cipher.getInstance("AES/ECB/PKCS5Padding")             // ECB leaks patterns, no integrity
cipher.init(Cipher.ENCRYPT_MODE, key)
```

**Do:**
```kotlin
val keyStore = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
val spec = KeyGenParameterSpec.Builder("notes-key",
        KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
    .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
    .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
    .setKeySize(256).build()
val key = keyStore.getKey("notes-key", null) as SecretKey?   // reuse the stored key; generate only when it is absent
    ?: KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        .apply { init(spec) }.generateKey()         // non-exportable, hardware-backed where available
val cipher = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE, key) }
val blob = cipher.iv + cipher.doFinal(plaintext)    // the Keystore picks a random IV; store it with the ciphertext
```

**Verify:** Decompile the release build (`jadx`, or `strings` on the iOS binary) and search for `SecretKeySpec(` fed by a literal, `/ECB/`, `DES`, `MD5`, `SHA1` and constant IVs: none protect data. Encrypt the same plaintext twice: the outputs differ; flip one ciphertext byte: decryption throws (`AEADBadTagException`).

### MOB-04 — Authentication, sessions and biometrics
[MASVS-AUTH-1 · MASVS-AUTH-2 · MASVS-AUTH-3 · A07:2025]

**Rule:** Authenticate against the server and keep only server-issued, expiring, revocable tokens on the device; run OAuth/OIDC with PKCE in the system browser (`ASWebAuthenticationSession`, Android Custom Tabs), never in a WebView, and revoke tokens server-side at logout. A biometric or PIN unlock must release a secret bound to the Keychain/Keystore (iOS access control such as `.biometryCurrentSet`; Android `BiometricPrompt` with a `CryptoObject`) instead of setting a boolean, and the server must require fresh authentication for sensitive operations.

**Avoid:**
```swift
LAContext().evaluatePolicy(.deviceOwnerAuthenticationWithBiometrics, localizedReason: "Unlock") { ok, _ in
    if ok { self.openVault(token: UserDefaults.standard.string(forKey: "token")) }
}   // a boolean that a runtime hook flips; the token is readable without any biometric check
```

**Do:**
```swift
// Info.plist needs NSFaceIDUsageDescription. Run both blocks off the main thread: SecItem calls block the caller.
let item: [CFString: Any] = [kSecClass: kSecClassGenericPassword,
                             kSecAttrService: "com.example.app.session", kSecAttrAccount: "refresh-token"]
// At login
let access = SecAccessControlCreateWithFlags(nil, kSecAttrAccessibleWhenPasscodeSetThisDeviceOnly,
                                             .biometryCurrentSet, nil)!
SecItemDelete(item as CFDictionary)                      // SecItemAdd returns errSecDuplicateItem if the item already exists
let add = item.merging([kSecAttrAccessControl: access, kSecValueData: tokenData]) { _, new in new }
guard SecItemAdd(add as CFDictionary, nil) == errSecSuccess else { throw SessionError.keychain }
// At unlock: the read itself shows Face ID / Touch ID
let context = LAContext()
context.localizedReason = "Unlock your session"
let read = item.merging([kSecReturnData: true, kSecUseAuthenticationContext: context]) { _, new in new }
var result: CFTypeRef?
guard SecItemCopyMatching(read as CFDictionary, &result) == errSecSuccess,
      let token = result as? Data else { return }        // no biometric match, no token
```

**Verify:** With Frida or objection, force the biometric callback to report success: protected data and API calls stay unavailable because no token is released. Enroll a new fingerprint or face: the stored item is invalidated and a full login is required. After logout, replaying the old access and refresh tokens against the API returns 401.

### MOB-05 — TLS only, certificate validation on
[MASVS-NETWORK-1 · A04:2025]

**Rule:** Send all traffic over TLS with the platform's default trust evaluation: no cleartext exception (iOS `NSAllowsArbitraryLoads`, `NSExceptionAllowsInsecureHTTPLoads`; Android `cleartextTrafficPermitted="true"` or the deprecated `usesCleartextTraffic="true"`) and no code that accepts any certificate or host name (custom `X509TrustManager`, `HostnameVerifier` returning true, `URLSession` challenge handler that always trusts). Trust for a debugging proxy goes in debug-only configuration (Android `<debug-overrides>`, a debug build variant), never in release code. Per Flutter's documentation, no platform network policy is enforced on sockets owned by Dart, so in Flutter also reject non-HTTPS URLs in Dart code.

**Avoid:**
```xml
<key>NSAppTransportSecurity</key>
<dict>
  <key>NSAllowsArbitraryLoads</key>
  <true/>   <!-- App Transport Security off for every connection, to reach one HTTP host -->
</dict>
```

**Do:**
```xml
<key>NSAppTransportSecurity</key>
<dict>
  <key>NSAllowsArbitraryLoads</key>
  <false/>   <!-- or delete the whole key: ATS is on by default -->
</dict>
<!-- No NSExceptionDomains entry with NSExceptionAllowsInsecureHTTPLoads: the HTTP host moves to HTTPS. -->
```

**Verify:** Route the release build through an intercepting proxy (mitmproxy, Burp) presenting a certificate the device does not trust: every request fails at the TLS handshake and no request body leaves the device; an `http://` URL is refused. Search the build for `NSAllowsArbitraryLoads`, `usesCleartextTraffic="true"`, `cleartextTrafficPermitted="true"`, `TrustManager` and `HostnameVerifier` implementations: none in release.

### MOB-06 — Certificate pinning proportionate to risk
[MASVS-NETWORK-2]

**Rule:** Apply pinning according to the app's risk profile: pin only when the threat model includes a mis-issued or rogue CA certificate (on iOS, also a user-installed CA; Android apps targeting API 24+ already distrust those) against endpoints you operate (banking, payments, health, high-value accounts); otherwise MOB-05 is the control, and never pin third-party hosts whose certificates you do not manage. When you pin, pin public-key (SPKI) hashes through platform configuration (Android `<pin-set>`, iOS `NSPinnedDomains`), ship at least one backup pin for a key kept offline, and accept the operating cost: rotating to the backup key needs no release, but ship the next backup pin before rotating again; rotating to an unpinned key locks users out until they update (on Android, until the pin-set `expiration`, after which pinning is off).

**Avoid:**
```xml
<domain-config>
  <domain includeSubdomains="true">api.example.com</domain>
  <pin-set>   <!-- one pin, no backup: the next key rotation cuts off every installed app -->
    <pin digest="SHA-256">7HIpactkIAq2Y49orFOOQKurWxmmSFZhBCoQYcRhJ3Y=</pin>
  </pin-set>
</domain-config>
```

**Do:**
```xml
<domain-config>
  <domain includeSubdomains="true">api.example.com</domain>
  <!-- expiration = release date + about 12 months; do not copy this date. From that day, or at once if it is already past,
       pinning is silently off and only MOB-05 trust applies: ship a release with a later date and current pins before it. -->
  <pin-set expiration="2027-11-30">
    <pin digest="SHA-256">7HIpactkIAq2Y49orFOOQKurWxmmSFZhBCoQYcRhJ3Y=</pin>   <!-- key in production -->
    <pin digest="SHA-256">fwza0LRMXouZHRC8Ei+4PyuldPDcf3UKgO/04cDM1oE=</pin>   <!-- backup key, held offline -->
  </pin-set>
</domain-config>
```

**Verify:** If pinning is on: present a certificate for the pinned host that chains to a CA the app trusts but whose key is not pinned (Android: a CA in the system store of a rooted emulator, because a user-installed CA is rejected by apps targeting API 24+ even without pinning; iOS: a user-installed root with full trust enabled) and requests fail, tested on the networking stack the app ships (in Flutter, the Dart HTTP client); in staging, switch the server to the backup key and the released app still connects; a rotation runbook and a forced-update path exist. If pinning is off: the threat model records the decision and its reason.

### MOB-07 — Deep links, URL schemes and intents
[MASVS-PLATFORM-1 · MASVS-CODE-4 · CWE-20]

**Rule:** Treat every inbound URL, universal/app link and intent extra as attacker-controlled: match it against an allowlist of routes, validate each parameter, and never let it carry credentials or perform a state-changing action without in-app confirmation by an authenticated user. Prefer verified HTTPS links (iOS Universal Links, Android App Links with `android:autoVerify="true"`) to custom schemes, which any app can register; on Android set `android:exported="false"` on every component that is not a deliberate entry point, never forward an `Intent` received from outside, create every `PendingIntent` with `FLAG_IMMUTABLE` around an explicit intent, share files only through a non-exported `FileProvider` limited to a dedicated directory with per-URI grants, and put no sensitive data in implicit intents or broadcasts (name the receiving app with `setPackage()`).

**Avoid:**
```swift
.onOpenURL { url in                                   // bank://transfer?to=FR76...&amount=500
    let q = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems
    api.transfer(to: q?.first { $0.name == "to" }?.value, amount: q?.first { $0.name == "amount" }?.value)
}   // any app or web page can open this URL: the transfer runs in the user's session
```

**Do:**
```swift
.onOpenURL { url in                                   // universal link https://app.example.com/transfer
    guard url.scheme == "https", url.host == "app.example.com",
          let route = Route(url) else { return }      // app-defined parser: allowlisted paths, typed and bounded params
    router.open(route)   // .transfer only pre-fills a confirmation screen; the user confirms, the server authorizes
}
// Android (Kotlin): PendingIntent.getActivity(context, 0, Intent(context, InboxActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
```

**Verify:** From a shell or a second app, open crafted links (`xcrun simctl openurl booted "<url>"`, `adb shell am start -a android.intent.action.VIEW -d "<url>"`) with unknown routes, extra or oversized parameters, and while logged out: no state change, no authenticated screen without login, no crash. `apkanalyzer manifest print` shows `exported="true"` only on intended entry points and on no file provider; every `PendingIntent` is created with `FLAG_IMMUTABLE`.

### MOB-08 — WebView configuration
[MASVS-PLATFORM-2 · A05:2025 · CWE-79]

**Rule:** Load only first-party HTTPS content from an allowlist of origins in a WebView, block navigation to anything else, and open external links in the system browser. Keep JavaScript, file access (`allowFileAccess`, `allowUniversalAccessFromFileURLs`) and native bridges (`onMessage`, `addJavascriptInterface`, `WKScriptMessageHandler`) off unless the page needs them, and validate every bridge message as untrusted input against a fixed set of actions.

**Avoid:**
```js
<WebView
  source={{ uri: route.params.url }}                  // page chosen by a deep link or push payload
  originWhitelist={['*']}
  onMessage={(e) => NativeBridge.call(JSON.parse(e.nativeEvent.data))}   // any loaded page drives native code
/>
```

**Do:**
```js
const ORIGIN = 'https://help.example.com';
const fromOrigin = (url) => url === ORIGIN || url.startsWith(`${ORIGIN}/`);

<WebView
  source={{ uri: `${ORIGIN}/faq` }}
  originWhitelist={[ORIGIN]}                               // prefix match (also passes help.example.com.evil.test): never the only check
  onShouldStartLoadWithRequest={(request) => fromOrigin(request.url)}    // the exact-origin check
  onMessage={(e) => {
    if (!fromOrigin(e.nativeEvent.url)) return;            // sender: frame origin on Android, frame URL on iOS
    handleHelpAction(parseHelpAction(e.nativeEvent.data)); // schema check; unknown actions dropped
  }}
/>
```

**Verify:** Try to make the WebView load `https://evil.example` and a `file:///` URL through a deep link, a link inside the page and a redirect: none renders in-app. From an injected page, post unexpected or malformed bridge messages: no native effect. Search the source for `originWhitelist={['*']}`, `setAllowUniversalAccessFromFileURLs(true)` and `addJavascriptInterface`: each remaining use is justified in review.

### MOB-09 — Minimal platform permissions
[MASVS-PRIVACY-1]

**Rule:** Declare and request only the permissions a shipped feature needs, at the moment of use, at the lowest scope (foreground before background, approximate before precise), and keep the app usable when the user refuses. Prefer system pickers that need no permission (Android photo picker and contact picker; iOS `PHPickerViewController`, `CNContactPickerViewController`), and review the permissions that third-party SDKs add to the merged manifest or `Info.plist`.

**Avoid:**
```xml
<uses-permission android:name="android.permission.READ_CONTACTS"/>               <!-- to pick one recipient -->
<uses-permission android:name="android.permission.READ_MEDIA_IMAGES"/>           <!-- to attach one photo -->
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>        <!-- to list nearby shops -->
<uses-permission android:name="android.permission.ACCESS_BACKGROUND_LOCATION"/>
```

**Do:**
```xml
<!-- Recipient: Intent(Intent.ACTION_PICK).setType(ContactsContract.CommonDataKinds.Phone.CONTENT_TYPE) (Email.CONTENT_TYPE for an
     address) returns the one entry the user picked, no permission. ActivityResultContracts.PickContact is not enough: it exposes
     only basic details (display name); phone or email from its result still needs READ_CONTACTS. -->
<!-- Photo: ActivityResultContracts.PickVisualMedia (photo picker), no permission. -->
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION"/>      <!-- city-level, asked when the shop list opens -->
```

**Verify:** List the permissions of the release artifact (`apkanalyzer manifest permissions app-release.apk`; `NS*UsageDescription` keys and entitlements on iOS) and map each one to a shipped feature: no unmapped entry. Refuse each prompt on a device: the feature degrades, the rest of the app works, and the prompt is not shown in a loop.

### MOB-10 — No secrets in the binary; enforce on the server
[MASVS-AUTH-1 · MASVS-CRYPTO-2 · A01:2025 · A06:2025 · CWE-862]

**Rule:** Assume an attacker reads and modifies everything shipped in the app (code, strings, config, `.env` values, obfuscated or not) and every request it sends, so ship no secret other than the logged-in user's own tokens: no API secret keys, signing keys, admin credentials or service passwords. Publishable client identifiers (OAuth client ID, publishable or restricted API keys) are not secrets but must be restricted server-side. Enforce every authorization decision, price, quota, feature entitlement and business rule on the server; client-side checks, including root/jailbreak detection, are not a security boundary (MOB-13).

**Avoid:**
```js
const res = await fetch('https://api.payments.example/v1/charges', {
  method: 'POST',
  headers: { Authorization: `Bearer ${Config.PAYMENT_SECRET_KEY}` },      // .env value, readable with `strings` on the unpacked app
  body: JSON.stringify({ amount: cart.total, premium: user.isPremium }),  // price and entitlement decided on the device
});
```

**Do:**
```js
const res = await fetch(`${API_URL}/orders`, {
  method: 'POST',
  headers: { Authorization: `Bearer ${accessToken}` },                    // the user's own session token
  body: JSON.stringify({ items: cart.items.map(({ sku, qty }) => ({ sku, qty })) }),
});
// The server authenticates the user, recomputes the total, checks the entitlement, then calls the
// payment API with a secret key that never leaves the backend.
```

**Verify:** Unpack the release artifact (`apktool d`, unzip the IPA, extract `index.android.bundle` / `main.jsbundle`) and run a secret scanner (gitleaks, trufflehog) plus `strings`: no server-side key or credential. Replay requests through a proxy with a tampered price, user id, role and feature flag: the server answers 403/400 or applies its own values.

### MOB-11 — Release build configuration and dependencies
[MASVS-RESILIENCE-3 · MASVS-RESILIENCE-4 · MASVS-CODE-3 · A02:2025 · A03:2025 · SSDF PW.4 · SSDF PW.6]

**Rule:** Release builds are non-debuggable, shrunk and obfuscated, signed with a key kept outside the repository, and stripped of debug menus, test endpoints, verbose logging and WebView debugging (Android `debuggable=false`; iOS no `get-task-allow` entitlement in the distributed build). Pin every dependency and SDK to an exact version in a committed lockfile and fail CI when a component has a known vulnerability (`npm audit`, `osv-scanner`, OWASP Dependency-Check).

**Avoid:**
```kotlin
buildTypes {
    release {
        isDebuggable = true                                   // debugger and run-as reach the app sandbox
        isMinifyEnabled = false
        signingConfig = signingConfigs.getByName("debug")     // public debug keystore
    }
}
```

**Do:**
```kotlin
buildTypes {
    release {
        isDebuggable = false
        isMinifyEnabled = true                                // R8 shrinking and obfuscation (AGP 9.3+: optimization { enable = true })
        isShrinkResources = true
        proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        signingConfig = signingConfigs.getByName("release")   // keystore and passwords come from the CI secret store
    }
}
```

**Verify:** On the release APK (for an app bundle, generate the APKs first): `apkanalyzer manifest debuggable app-release.apk` prints `false` and `adb shell run-as <package>` is refused; `codesign -d --entitlements - <App>.app` shows no `get-task-allow` set to true; decompiled class names are renamed; `apksigner verify --print-certs` shows the release certificate. The lockfile is committed and the dependency scan passes in CI.

### MOB-12 — Privacy: data minimization and consent
[MASVS-PRIVACY-1 · MASVS-PRIVACY-2 · MASVS-PRIVACY-3 · MASVS-PRIVACY-4]

**Rule:** Send to your backend only the fields a feature needs, and to third-party SDKs (analytics, advertising, attribution, crash reporting) only events keyed by an app-scoped resettable ID, never a device or advertising identifier or the account's email, phone number or user ID; start analytics, advertising and attribution SDKs only after a recorded opt-in (on iOS, cross-app tracking also requires `ATTrackingManager` authorization). Declare what is collected (`PrivacyInfo.xcprivacy`, App Store privacy details, Play Data safety form) and provide in-app consent withdrawal and account and data deletion.

**Avoid:**
```swift
// AppDelegate didFinishLaunching: the SDK starts and identifies the user before any consent
Analytics.start(key: analyticsKey)
Analytics.identify(user.email, traits: ["birthDate": user.birthDate, "location": lastLocation,
    "idfa": ASIdentifierManager.shared().advertisingIdentifier.uuidString])
```

**Do:**
```swift
guard consent.analyticsGranted else { return }           // recorded opt-in, revocable from the settings screen
Analytics.start(key: analyticsKey)                       // Analytics: the app's wrapper around the SDK
Analytics.identify(installID)                            // random UUID created by the app, reset on opt-out
Analytics.track("checkout_completed", ["plan": plan.tier])   // no email, birth date, location or IDFA
// Read the IDFA only after ATTrackingManager.requestTrackingAuthorization reports .authorized.
```

**Verify:** Proxy a fresh install: before consent, no request reaches analytics or advertising hosts; after consent, payloads contain no email, phone number, precise location, IDFA/AAID or any field outside the documented data inventory. Withdraw consent: traffic to those hosts stops. Delete the account in-app: server-side data is removed and local stores are wiped.

### MOB-13 — App and update integrity
[MASVS-RESILIENCE-1 · MASVS-RESILIENCE-2 · A08:2025 · SSDF PS.2]

**Rule:** For high-risk operations (login, payment, account recovery, credential change), have the app request a platform attestation bound to the request (Android Play Integrity with a `requestHash`; iOS App Attest, `DCAppAttestService`, with a one-time server challenge) and verify it on the server before acting: the app never reads or trusts the verdict, and the server treats a missing or failed attestation as a risk signal (refuse, step up, limit). Over-the-air JavaScript or asset updates must be signed and verified by the app before they run (for example Expo Updates code signing, `codeSigningCertificate`), with the private key kept out of the repository and the update server.

**Avoid:**
```kotlin
if (isDeviceRooted() || !signatureMatches()) {     // checks that run inside the app the attacker controls
    showBlockedScreen()
} else {
    api.transfer(transferPayload)                   // the server accepts the same call from a patched app or a script
}
```

**Do:**
```kotlin
// Once: tokenProvider comes from IntegrityManagerFactory.createStandard(context).prepareIntegrityToken(...)
val request = StandardIntegrityTokenRequest.builder()
    .setRequestHash(sha256Base64(transferPayload))  // binds the token to this exact request
    .build()
tokenProvider.request(request).addOnSuccessListener { response ->
    api.transfer(transferPayload, integrityToken = response.token())   // the app never reads the verdict
}
// Server: decode the token through Google's decodeIntegrityToken API, then require requestHash == hash of the received
// payload, appRecognitionVerdict PLAY_RECOGNIZED and MEETS_DEVICE_INTEGRITY before executing; else refuse or step up.
```

**Verify:** Replay a high-risk API call from a script without a token, with a token captured from a different request, and from a re-signed build or a rooted or emulated device: the server refuses or steps up each one and logs the verdict it acted on. Publish an over-the-air update that is unsigned or signed with another key to a test channel: the app does not run it.

### MOB-14 — Minimum platform version and enforced updates
[MASVS-CODE-1 · MASVS-CODE-2]

**Rule:** Set the minimum OS version deliberately (Android `minSdk`, the iOS deployment target): high enough that every platform control the app relies on exists and that supported devices still receive security patches, and raise it on a schedule. Send the app version with every API request and let the server compare it with a minimum version it controls: below it, the API refuses the request with a dedicated update-required error and the app shows a blocking update screen, so a build with a known vulnerability can be retired without waiting for users (on Android the screen can start an immediate in-app update, `AppUpdateType.IMMEDIATE`).

**Avoid:**
```kotlin
defaultConfig {
    minSdk = 21        // never revisited: predates KeyGenParameterSpec (API 23) and the Network Security Config (API 24)
}
// No version check anywhere: a build with a known vulnerability keeps talking to the API for years.
```

**Do:**
```kotlin
defaultConfig {
    minSdk = 29        // an explicit, recorded choice (here Android 10), reviewed at each release
}
// Every request carries the app version; the server holds the minimum supported version and refuses older builds:
if (error.code == "update_required") {              // enforced by the API, so skipping the screen gains nothing
    navigator.replaceAll(UpdateRequiredScreen)      // blocking screen with the store link
}
```

**Verify:** Read the minimum OS version from the release artifact (`apkanalyzer manifest min-sdk app-release.apk`; the deployment target of the Xcode target) and compare it with the recorded decision. In staging, raise the server-side minimum above the installed build's version: every API call from that build, including one replayed outside the app, is refused with the update-required error, the app shows the blocking screen, and an up-to-date build is unaffected.
