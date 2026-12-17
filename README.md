# RehabAssist｜智慧復健訓練整合平台

**讓專業復健指導從治療室延伸到家中。**

在家做復健時，你是否曾經不知道自己的動作有沒有做對、忘記已經做了幾次，或是不確定每天該完成哪些訓練？

RehabAssist 是一套以居家復健為核心的智慧訓練平台，讓患者即使離開醫療院所，也能在熟悉的生活環境中，依照治療師安排的復健計畫持續練習。

打開手機，選擇今天的訓練項目，就能跟著 3D 虛擬人物的動作示範開始復健。系統透過相機辨識全身及手部動作，在練習過程中提供即時文字與語音提示，並自動記錄完成次數。每次訓練結束後，患者都能回顧自己的訓練紀錄，了解復健進度，而不必再靠自己記憶每一次的練習情形。

對治療師而言，RehabAssist 不只是查看紀錄的工具，更能依照不同患者的需求安排個人化的復健計畫，甚至自行設計專屬的 3D 動作示範。透過訓練紀錄、即時聊天與視訊功能，治療師也能持續關心患者的居家訓練情形，使復健指導不再侷限於回診時間。

除了手機，RehabAssist 也支援搭配攝影機的 Android TV 全身復健訓練。使用者可以在客廳透過大螢幕觀看動作示範，選擇更符合自身習慣的訓練方式。

我們希望 RehabAssist 成為患者與治療師之間的橋梁，將復健計畫、動作示範、訓練回饋和進度追蹤串聯起來，讓居家復健更直覺、更便利，也更有方向。

---

## 下載與使用

- [前往下載頁面（GitHub Releases）](https://github.com/Yang20040522/tkuim_project/releases)：手機版、電視版安裝包及專題交付附件。
- [使用說明](USER_GUIDE.md)：了解如何操作 RehabAssist。
- [安裝與部署說明](INSTALL.md)：自行建置與部署系統。
- [交付狀態與已知限制](docs/DELIVERY_STATUS.md)：確認目前版本的驗證情形。

> RehabAssist 為教學與研究用途的復健輔助平台，不能取代醫療專業診斷與治療。

<details>
<summary>開發及交付參考資料</summary>

## 取得交付內容

- [GitHub Releases：APK、後端 JAR、資料庫與合成資料附件](https://github.com/Yang20040522/tkuim_project/releases)
- [安裝、建置與部署：INSTALL.md](INSTALL.md)
- [操作說明：USER_GUIDE.md](USER_GUIDE.md)
- [交付驗證與已知限制](docs/DELIVERY_STATUS.md)
- [資料庫重建入口](delivery/database/README.md)
- [資料集與合成範例說明](delivery/datasets/README.md)

請先讀交付驗證；本專題不提供正式患者資料、共用帳密或已獲臨床驗證的 ML 模型。Release 的 SHA-256 與各來源 Commit 以附件 `SHA256SUMS.txt`、`release-manifest.json` 為準，不以舊驗收紀錄代替本次結果。

## 系統與分支

| 子系統 | 原始碼位置 | 職責 |
|---|---|---|
| 手機患者／治療師 App | 本 Repository 的 `master` | 訓練、計畫、管理、聊天／視訊、研究同意及審核 |
| Android TV 患者 App | 同 Repository 的 `codex/android-tv-client` | 遙控器操作、Pi 相機與全身復健；不是手機介面的單純放大 |
| Spring Boot 後端 | [trianing-system](https://github.com/Andrew05049487/trianing-system) 的 `main` | 帳號、綁定、指派、歷史、聊天、圖片／影片與研究權限 |
| MySQL | 後端 V001～V005；本 Repo 附原版副本 | 29 張表，最終基準 257 欄／34 FK；v4 CHECK 缺口見限制 |
| Raspberry Pi Camera | TV 分支 `tools/pi/` | JPEG WebSocket；IMX500 可提供 person ROI；不執行手部研究 |
| Python ML 工具 | `ml/` | 分組資料集、訓練／匯出與 ONNX parity，尚無核准正式模型 |

兩個 Flutter 分支保有各自平台行為，**不可整支互相覆蓋或合併來建置**。後端、TV 的精確來源版本亦收錄於 Release，不必依賴持續移動的分支 HEAD。

## 系統架構

```text
手機相機 ── RTMDet / RTMPose WholeBody ── 全身復健規則、計次與研究
         └─ Android MediaPipe Hand ───── 手部 21 點、手部訓練與研究

Pi Camera / IMX500 ── JPEG WebSocket (+可選 ROI) ── TV BodyPoseEngine / RTMPose
                                                      │
Flutter 手機／TV ── HTTPS REST / 聊天 WebSocket ── Spring Boot ── MySQL
       │                                                │
       ├─ 3D GLB / Three.js 示範                         └─ Resend 寄信
       ├─ ZEGO 視訊
       └─ Cloudflare Worker ── Gemini AI 助手
```

姿態辨識與 ML 動作品質分類不同：骨架辨識、規則計次與 3D 示範已有實作；研究分類模型仍需適當資料、獨立審核及部署核准，不能把「偵測到人」視為 ML 判定合格。

## 主要功能

### 患者手機端

- 共用帳密登入、患者註冊、Google 患者登入、密碼復原、個人資料與頭像。
- 我的復健動作、治療師指派、每日計畫、預設動作及自訂動作 3D 預覽／訓練。
- 全身 RTMPose、手部 MediaPipe 21 點，回饋、計次、組數與訓練歷史。
- 與綁定治療師／好友聊天、已讀與視訊入口；通知及 AI 助手。
- 自願本機研究收集；另行同意才可同步匿名樣本，拒絕研究不影響一般復健。

### 治療師手機端

- Dashboard、患者綁定／管理、自訂動作、統一指派與復健計畫。
- 首頁／訊息雙分頁，既有聊天與通話。
- 有研究範圍授權者可看骨架時序、標註、提交；獨立審核者核准／退回／要求重採。
- 管理入口由後端授權決定，沒有公開管理者註冊或自行升權開關。

### TV 與 Pi

- 橫向、DPAD／返回鍵、TV Launcher、相機 IP 設定及全身訓練。
- Pi 提供影像，TV 執行 RTMPose；body 研究與 phone hand 研究分開版本／特徵。
- `PiHandSource` 為 legacy／experimental，不是正式 TV 研究流程。

## 環境摘要

已採用 Flutter 3.41.9／Dart 3.11.5；建議 JDK 21、Android SDK 36、Python 3.12 以上及 MySQL 8.4 LTS。實際本次環境與執行結果見驗證文件。套件以 `pubspec.lock` 與 `ml/requirements*.txt` 為準；不要為安裝而任意升版。

```powershell
git clone https://github.com/Yang20040522/tkuim_project.git
cd tkuim_project
flutter doctor -v
flutter pub get --enforce-lockfile
flutter run --dart-define=API_BASE_URL=https://你的後端網域
```

以上只啟動手機；**不會自動建立資料庫或部署後端**。完整步驟請讀 INSTALL。

## 專案目錄

```text
lib/
  actions/ controllers/       復健動作規則、狀態與計次
  core/                      API、平台與共用視覺設定
  features/account/          帳號、患者／治療師頁面
  features/chat/ friends/    真人聊天與好友
  features/custom_exercise/  3D 編輯、儲存、指派及播放
  features/rehab/            手部／全身訓練
  features/rehab_ml/         同意、樣本、標註、審核與模型框架
  features/history/ plan/    紀錄與復健計畫
  services/ widgets/ models/ 推論、相機、資料模型與共用元件
android/                     原生 MediaPipe、相機、Manifest 與打包
assets/                      ONNX、GLB、音效與示範素材
ml/                          Python 契約、特徵、標註範本及訓練工具
test/                        Dart 測試與明確標記的合成 fixture
delivery/                    原版 MySQL SQL、合成資料與重建說明
tools/                       驗證、交付掃描與附件打包工具
docs/                        歷次開發／驗證紀錄及本次限制
```

本機 `build/`、`release/`、ML 真實資料／模型輸出、憑證與研究匯出不提交 Git。大型 APK 只透過 Releases 提供。

## 資料、模型與外部服務邊界

- 提供：資料庫 DDL、預設動作 catalog seed、特徵／標註契約、合成測試範例及模型訓練程式。
- 不提供：正式資料庫備份、真實個資、專業標註資料集或可宣稱臨床準確率的模型。
- RTMDet／RTMPose／MediaPipe 是姿態估測依賴，不等於已完成本專題 ML 品質分類模型。
- Cloudflare Worker 原始碼未包含於這兩個 Repo，獨立重建 AI 助手仍需補交中介服務。
- 為保留原專題展示功能，依擁有者指示保留既有 ZEGO 展示設定。此做法不代表正式金鑰管理；不要放入正式服務憑證。第三方素材／模型授權與來源仍須團隊確認，未擅自新增整體開源授權。

</details>
