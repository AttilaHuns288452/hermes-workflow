# Native auth, standalone APK, and device connectivity

How to make a real auth flow work on an Android phone when the same app also has a web build.

## Pick the auth surface first

| Surface | OAuth redirect | Works? |
|---|---|---|
| Web build (browser) | registered `http://localhost:PORT` or an `https://` URL | yes, if that exact URI is on the client |
| Expo Go on a phone | `http://localhost:...` resolves to the phone itself; custom schemes are not part of the app | no |
| Dev build / APK | custom scheme handled by the app's own intent filter, or the native Google Sign-In SDK | yes |

A Google **Web** client only accepts http(s) redirect URIs. Sending it a custom scheme
(`myapp://auth`) fails at the redirect check with "You can't sign in to this app because it
doesn't comply with Google's OAuth 2.0 policy for keeping apps secure". Do not retry that
path; go native.

## Google OAuth client types

| Type | Identified by | Notes |
|---|---|---|
| Web | JS origins + redirect URIs (https, or `http://localhost`) | used by the browser flow and as `webClientId` for native sign-in |
| Android | package name + SHA-1 of the signing certificate | no secret; matches at runtime |
| iOS | bundle id + URL scheme | needed for iOS |

For a native app whose backend verifies the ID token, use the native SDK with the **Web**
client id as `webClientId`, and register an **Android** client for the app's package + the
SHA-1 of the keystore that signs the installed APK. The token audience is then the Web
client id, which is what the backend already checks.

The Google Cloud console rejects automated browsers ("This browser or app may not be
secure"). Client creation is a hand-off: give the user the exact type, name, package and
SHA-1, then continue once the client exists. No rebuild is needed after adding an Android
client; the match happens at runtime.

## Native Google Sign-In in Expo

1. Set `expo.android.package` in `app.json` (e.g. `com.company.app`).
2. `npx expo install @react-native-google-signin/google-signin` (adds its config plugin).
3. Keep platform files so the web bundle never imports the native module:

```js
// src/lib/googleSignIn.native.js
import { GoogleSignin } from '@react-native-google-signin/google-signin';
import { GOOGLE_CLIENT_ID } from './config';

export async function requestGoogleIdToken() {
  GoogleSignin.configure({ webClientId: GOOGLE_CLIENT_ID, offlineAccess: false });
  await GoogleSignin.hasPlayServices({ showPlayServicesUpdateDialog: true });
  const res = await GoogleSignin.signIn();
  if (res?.type === 'cancelled') throw new Error('Google sign-in was cancelled.');
  const idToken = res?.data?.idToken ?? res?.idToken;
  if (!idToken) throw new Error('Google sign-in failed.');
  return { idToken };
}
```

```js
// src/lib/googleSignIn.web.js
// Web uses the browser redirect flow instead; never call this there.
export async function requestGoogleIdToken() {
  throw new Error('Google sign-in is not available in this build.');
}
```

Import `./googleSignIn` (no extension) so Metro resolves `.native.js` for Android and
`.web.js` for the browser bundle.

4. Exchange the ID token at the backend (`POST /auth/google { idToken }`).
5. The Android client's SHA-1 must match the key that signed the installed APK. Expo's
generated project ships `android/app/debug.keystore` (alias `androiddebugkey`, storepass
`android`) and the template signs **release** with it too:

```bash
keytool -list -v -keystore android/app/debug.keystore -alias androiddebugkey \
  -storepass android -keypass android | grep SHA1
```

A `DEVELOPER_ERROR` / status 10 from the SDK means package or SHA-1 mismatch, not a code bug.

## Build a standalone APK locally (no EAS)

```bash
npx expo prebuild -p android --no-install
cd android && ./gradlew assembleRelease
# -> app/build/outputs/apk/release/app-release.apk
```

The first build pulls Gradle plus the NDK/CMake work and runs ~10 minutes; run it detached
with a generous memory limit (`systemd-run --user --unit=... --property=MemoryMax=12G ...`)
and log to a file inside the project, not `/tmp`, so a restart does not lose the log.
For a phone-only build add `-PreactNativeArchitectures=arm64-v8a`; the all-ABI APK is ~120 MB.

Verify the artifact, do not trust the exit code alone:

```bash
BT=$(ls -d ~/Android/Sdk/build-tools/* | tail -1)
$BT/aapt2 dump badging app-release.apk | grep -E '^package|launchable'
$BT/apksigner verify --print-certs app-release.apk | grep -i SHA-1
unzip -p app-release.apk assets/index.android.bundle | strings | grep -c '<api-host>'
```

## Device to local API

- `EXPO_PUBLIC_*` values are inlined per bundle. A release APK bakes them; a dev server
  inlines them at serve time. Point `EXPO_PUBLIC_API_URL` at a host the device can reach
  (the machine's LAN IP), never `localhost`.
- Phone: allow the API and Metro ports through the host firewall. With ufw default-deny,
  Expo Go sits on the loading screen forever; `ufw allow <port>/tcp` fixes it.
- Emulator: `adb reverse tcp:<port> tcp:<port>` maps device localhost to the host.

### Release builds block cleartext HTTP

Android refuses cleartext traffic for apps targeting API 28+. Expo Go permits it and a dev
build often does; the release APK does not. Symptom: every request fails with the app's
"cannot reach servers" message even though the host and firewall are fine.

```json
["expo-build-properties", { "android": { "usesCleartextTraffic": true } }]
```

Adding `android:usesCleartextTraffic="true"` to `<application>` in the generated manifest
works for one local build but prebuild drops it, so keep the plugin entry. Verify the built
artifact, not the config:

```bash
aapt2 dump xmltree --file AndroidManifest.xml app-release.apk | grep usesCleartextTraffic
```

Serving the APK to a phone without USB: `python3 -m http.server 8090 --bind 0.0.0.0
--directory ~/Downloads`, `ufw allow 8090/tcp`, then open `http://<lan-ip>:8090/app.apk` on
the phone. Same signing key installs over the previous build. While sideloading, rebuild and
reinstall IS the update path; skip in-app "new version" checks until the app is distributed.

## Verifying auth without a phone

The web build (`npx expo start --web`) renders the same screens and calls the same API, so
drive sign-up / sign-in / reset there with Playwright. For a true email flow, read the real
OTP from the mail provider (Gmail API with a refresh token) instead of stubbing it.

React Native Web selectors: inputs are best addressed as `input[aria-label="Email"]` because
`getByLabel('Password')` also matches the `Show password` toggle. Pressables render as
`role=button` (bottom tabs as `role=tab`) and their accessible name can absorb sibling text,
so pass `exact: true` on role names or `getByRole('tab', { name: 'Me' })` also matches Home.

The Google implicit-flow redirect carries `id_token` in the URL fragment but does **not**
echo the nonce there; the nonce is a claim inside the token. Validate it by decoding the
payload (`JSON.parse(atob(token.split('.')[1]))`), or the check always fails.

Google's account chooser ignores synthetic `element.click()`; click the real
`button[name="chooser[select]"]` inside the account `li`. The consent page then works with a
normal "Allow" button.

## Account state dead ends (email-OTP auth)

When a user says "no code ever arrives", inspect the server's gates before the mail provider.

- Sign-up on an address that already exists normally returns 202 and sends nothing
  (anti-enumeration). Someone who first signed in with Google and then tries Sign Up will
  wait forever. Send them to password reset instead; Sign Up is only for new addresses.
- OAuth-first accounts frequently have no password credential. If the reset request or
  verify step requires `credential !== null`, those users can never add a password: Sign Up
  sends nothing and Forgot Password reports invalid. Allow reset for any active,
  email-verified account, and make the confirm step create the credential when the update
  matches zero rows (insert instead of requiring `count === 1`).
- Verify that path with a fixture: insert a user with `email_verified_at` set and no
  credential row, then run request -> read the real code -> verify -> confirm -> sign in.
  Never set a password on a real user's account just to test.
- A backend that pings the database on boot should retry that first ping a few times; a
  suspended serverless Postgres (Neon) fails the first connection and aborts the process.

## Pitfalls

- Do not chase Expo Go with custom-scheme redirects; it cannot receive them. Plan a dev
  build the moment a native OAuth provider is in scope.
- `adb devices` can briefly show empty while the emulator is still alive; check the emulator
  process/unit before declaring it dead and rebuilding state.
- Timebox emulator GPU/input debugging: if taps crash the emulator, move to a physical
  device over USB (`adb install`) instead of cycling GPU flags. The phone is ground truth.
