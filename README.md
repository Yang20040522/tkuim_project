# RehabAssist Android TV 患者端

本分支 `codex/android-tv-client` 是獨立 TV Client，不可整支覆蓋手機 master。

- [完整安裝／資料庫／部署說明](https://github.com/Yang20040522/tkuim_project/blob/master/INSTALL.md)
- [使用說明](https://github.com/Yang20040522/tkuim_project/blob/master/USER_GUIDE.md)
- [下載手機／TV APK 與版本化來源](https://github.com/Yang20040522/tkuim_project/releases)

## 功能邊界

TV 以遙控器操作患者首頁、計畫、動作示範及全身復健。Pi 相機透過 JPEG WebSocket 提供影像，可帶 IMX500 person ROI；TV BodyPoseEngine 執行 RTMPose WholeBody。TV 不承擔正式 MediaPipe Hand／PiHandSource 研究流程。

後端預設與手機一致：`https://rehabassist-backend.onrender.com`。要使用自己的後端，請於建置時指定 API_BASE_URL。原始碼不會自動建立資料庫或開啟研究收集。

## 建置

```powershell
flutter pub get --enforce-lockfile
flutter test test/core/api_config_validation_test.dart test/features/tv
flutter build apk --release --dart-define=TV_CLIENT=true --dart-define=API_BASE_URL=https://你的後端網域
```

產物：`build/app/outputs/flutter-apk/app-release.apk`。交付 Release 另以明確的 TV 檔名提供，避免與手機 APK 混用。

現行 package 為 `com.example.flutter_body`，與手機版相同，請安裝到不同裝置；不要為了共存任意改 package／OAuth。保留 Leanback Launcher、橫向及非必要 touchscreen。使用專案現有展示簽章，非正式商店 keystore。

## Pi

原始碼在 `tools/pi/camera_server.py`，測試在 `tools/pi/test_camera_server.py`；既有 WebSocket 埠 8765。請自行準備相容的 Pi／AI Camera 及官方 IMX500／Picamera2 套件；此交付不修改原團隊設備網路、服務或 SSH。

## 限制

研究樣本須有效同意／範圍授權／保存政策；body 與 hand 不混用。公開附件只含合成格式範例，沒有專業標註正式資料集或已核准 ML 模型。新建資料庫須閱讀主分支 delivery/database/README.md 的 V006 相容補丁與實機未驗收說明。

依擁有者功能優先指示保留原 ZEGO 展示設定；它不是正式金鑰保護設計。第三方服務、實機相機、完整 DB／私網部署與素材授權仍需各環境擁有者確認。
