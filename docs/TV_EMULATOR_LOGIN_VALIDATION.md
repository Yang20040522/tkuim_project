# Android TV Emulator Login Validation — 2026-10-08

## Scope / baseline

Existing TV worktree `.worktrees/round2-tv`, branch `codex/android-tv-client`, baseline `64b83c2ef9807bd7148b0b9382cb4487b3a13535`. Only emulator-5554 operated; physical phone untouched. Seven pre-existing generated Linux/macOS/Windows changes preserved and excluded. No new branch, push, wholesale merge, backend change, deployment, Pi or direct Lab DB/Tailscale access.

## 1. Root cause — PASS

Emulator clock was `2026-09-09T01:29:44Z` while the Render TLS certificate starts `2026-09-21T22:04:31Z` (expires `2026-12-20T23:04:28Z`). Therefore HTTPS certificate validation failed before the login request reached HTTP auth handling. AuthService's generic catch converted the transport failure into the same network message. Not a root-path404 outage, role rejection, missing token or JSON contract mismatch.

## 2. Evidence — PASS

- Windows validated normal TLS, and POST `/api/auth/login` with explicitly invalid probe returned401 and `{code:INVALID_CREDENTIALS,message:帳號或密碼錯誤}`.
- Emulator DNS resolved the Render name to216.24.57.18; ICMP probes lost packets, which does not diagnose HTTPS failure.
- Actual Debug app A/B, same APK/endpoint/invalid input: original September9 clock → `Auth login failure: HandshakeException TLS_CERTIFICATE_VERIFY_FAILED` and network error UI; system time refresh → backend `帳號或密碼錯誤` UI.
- Temporary clock A/B used Android `time_detector set_time_state_for_tests`, with `network_time_update_service force_refresh` in finally. Final clock October8 UTC, automatic time detection still true. No TLS bypass/trust-all, HTTP downgrade or emulator data reset.
- Actual final Release APK also returned `帳號或密碼錯誤` with D-pad submission, without Debug logging or an unhandled App exception.

## 3. Files changed — PASS

- `lib/features/account/auth_service.dart`: Debug-only safe exception type and constant TLS category; never logs raw exception/request/response, identifiers, passwords or tokens. Release message unchanged.
- `lib/features/tv/tv_home_screen.dart`: missing settings entry `資料與隱私` now opens existing shared ResearchPrivacyPage; no new research controls or consent changes.
- `test/features/tv/tv_client_test.dart`: TV patient/therapist routing and settings→single OFF privacy control→back regression tests.
- `docs/TV_EMULATOR_LOGIN_VALIDATION.md`: actual evidence and limitations.

Temporary non-text key diagnostic removed completely from `lib/core/ui/tv_ui.dart`; its normalized Git blob equals HEAD (`2c4b2073f0d476749c2556c5331a0a7950893d87`). No final core/navigation modification. No dependencies, native code, API URL, Session or research-state changes.

## 4. Network test result — PASS

Actual emulator HTTPS login application response received after clock correction. DNS PASS; ICMP packet loss not treated as HTTP outage. INTERNET declared/granted in installed package. No HTTP proxy configured. No random packages installed.

## 5. Render auth endpoint result — PASS

Windows401 INVALID_CREDENTIALS; emulator Debug and Release display the matching backend authentication message. Default ApiConfig URL is `https://trianing-system-1.onrender.com`; final builds only add TV_CLIENT=true, no local API_BASE_URL override. Source launch/tools checked; no relevant unexpected API override found. Root-path404 is expected, not a login endpoint failure.

Backend main inspected read-only: AuthController.login→AuthService.login→AuthLoginResponse(message,userId,name,email,accountId,role,bindingCode,friendCode,customExerciseToken,googleLinked). Client accepts success JSON and preserves PATIENT/userId/nonempty token checks in PatientLoginSession. No fake token, therapist-as-patient fallback or contract workaround.

## 6. TV launch result — PASS

Actual Debug/Release from TV worktree installed successfully on emulator-5554. TV brand/role selector rendered; normal startup has no App crash. Explicit TV_CLIENT=true configures TV capabilities before routes. AppPlatform→splash→role selector→TvLoginForm path inspected and existing entry-point widget test passed. Momentary Splash text itself was not captured separately in emulator; static/widget path verified.

## 7. TV login screen result — PASS

Actual TV layout, identifier/password fields, login/back controls and keyboard input verified via UI hierarchy. No mobile role-selection/therapist UI used.

## 8. Invalid-login behavior — PASS

Actual final Release app: invalid probe yields `帳號或密碼錯誤`, not generic network error. Auth response is not treated as successful login. Only intentionally invalid credentials submitted; none committed as valid accounts.

## 9. Successful patient login — NOT RUN

No authorized valid patient credential supplied/available to this task. Did not search credential stores, invent credentials, register a new production user or bypass login. This is not a successful-authentication claim.

## 10. TvHomeScreen result — PARTIAL

Widget tests PASS (renders, routes/selection/back/sizes) and PATIENT→TvHomeScreen routing verified. Actual authenticated emulator home/plan loading NOT RUN because valid credentials unavailable. No UI harness was substituted for real authenticated acceptance.

## 11. D-pad navigation — PASS

Actual Android input source matters: use `adb -s emulator-5554 shell input dpad keyevent 23` for Center, not the default keyboard source. Center opened TV login; Enter also worked. With software keyboard closed using Back, Down moved identifier→password→login. Center activated validation; final Release D-pad submission received auth error. When IME is open, arrow keys belong to editing/keyboard navigation; close it before traversing App controls. Existing shortcuts unchanged.

Launcher installation prompt briefly stole foreground during a diagnostic attempt; activity event history confirmed it. Re-entered the App and verified foreground before testing, rather than calling an unsubmitted probe successful.

## 12. Privacy UI — PARTIAL

Added TV settings route to existing privacy page. Widget PASS: one SwitchListTile `允許匿名復健研究資料收集`, OFF, back returns settings; no separate local/cloud primary controls. Existing collection gate tests ensure OFF does not authorize research or block ordinary rehabilitation. Actual authenticated emulator settings/privacy NOT RUN. No production consent toggled, sample uploaded or data deleted.

## 13. Seven body actions — PASS

Registry and UI mapping verified for standing_knee_raise,draw_circle,overhead_reach,raise_both_arms,elbow_forward,sit_to_stand,lateral_step. ActionListScreen maps corresponding ActionTypes (standing knee raise uses the established wipeBody type). Registry/capability tests PASS; no physical movement or Pi connection requested. Actual patient's plan/catalog loading NOT RUN.

## 14. Focused tests — PASS

```powershell
flutter test --no-pub --reporter json test/features/tv test/features/rehab_ml test/features/account/patient_login_session_test.dart test/features/account/google_auth_api_client_test.dart
```

147/147 non-hidden tests PASS, exit0,14.0s. Includes TV entry/capabilities/login focus/routing/home, privacy/gate, R8 seven-action registry/session, R7 protocol/ROI, patient role/token/session and Google API compatibility. No test deleted, skipped or weakened. No full app suite run/claim.

## 15. Analyze — PASS

```powershell
flutter analyze --no-pub lib/features/account/auth_service.dart lib/features/tv/tv_home_screen.dart test/features/tv/tv_client_test.dart
```

0 issues, exit0. Only changed Dart files formatted; temporary key diagnostics removed. `git diff --check` PASS. Line-ending warnings are not diff-check failures.

## 16. Debug APK — PASS

Final command `flutter build apk --debug --no-pub --dart-define=TV_CLIENT=true`, exit0,21.5s. Path:
`C:/Users/kuoja/Documents/GitHub/tkuim_project/.worktrees/round2-tv/build/app/outputs/flutter-apk/app-debug.apk`
629027235bytes (599.89MiB).

## 17. Release APK — PASS

Command `flutter build apk --release --no-pub --dart-define=TV_CLIENT=true`, exit0,73.5s. Path:
`C:/Users/kuoja/Documents/GitHub/tkuim_project/.worktrees/round2-tv/build/app/outputs/flutter-apk/app-release.apk`
497914327bytes (474.85MiB). Installed and invalid-login behavior verified on emulator-5554.

aapt parsed package com.example.flutter_body,version1.0(1),min24,target36,arm64-v8a/armeabi-v7a/x86_64 and leanback launchable MainActivity. Existing signing/minify/dependency settings unchanged. Master/mobile APK not built or installed.

## 18. APK hashes — PASS

- Debug SHA256: `2e92f8a891e2b9060482d239939be799244fe93cb2661a2d99d00d28f867f246`.
- Release SHA256: `f6035fb11a90402a5e52f0b01156426421ea82beca73cd1cfb9848b974aadd58`.

## 19. Git commit

One scoped local fix commit; exact SHA recorded in completion report / git log. No empty commit, new branch, push or merge. Only the four task files above included.

## 20. Git status

Seven historical generated desktop modifications retained and excluded. Temporary core diagnostic is content-identical to HEAD, not part of commit. Final status verified at commit completion; no unknown work discarded. Diagnostic logs/screenshots/build artifacts kept ignored under .dart_tool/build, not committed.

## 21. Deployment — NOT RUN

No Render settings/deploy/backend modification.

## 22. Pi access — NOT RUN

No SSH, service restart, camera stream or networking access.

## 23. Lab DB access — NOT RUN

No direct DB connection/migration/grant/data change. Only user-authorized invalid-login API probes sent. No Tailscale operation.

## Reproduction / remaining acceptance

If TLS failure recurs after restoring an old emulator snapshot, check its clock and use the existing Android system automatic time refresh; do not disable certificate verification:

```powershell
& "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" -s emulator-5554 shell date
& "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" -s emulator-5554 shell cmd network_time_update_service force_refresh
```

Then log in using an independently authorized existing PATIENT account. Verify TvHomeScreen→設定→資料與隱私 and plan/action data. These authenticated steps remain NOT RUN, not failed tests. If NTP refresh fails, investigate emulator time/network configuration rather than weakening TLS. No new round started.
