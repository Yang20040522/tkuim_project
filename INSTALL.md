# RehabAssist 安裝、編譯與部署說明

本文件面向第一次接觸專案的人。先看 [交付狀態](docs/DELIVERY_STATUS.md)；未實際執行的項目不代表可正常部署。**不要對既有 Lab／Production 重跑初始化 SQL，也不要用 Hibernate update 修補差異。**

## 1. 先選擇目的

| 目的 | 需要 |
|---|---|
| 安裝展示 App | Release 的手機或 TV APK、可用後端、個人測試帳號 |
| 重建一般復健系統 | 手機／TV 原始碼、後端 JAR 或原始碼、MySQL、環境變數 |
| 完整重建外部服務 | 另需 Google OAuth、Resend、ZEGO、AI Worker、網域與 HTTPS |
| 研究／ML | 自願同意、範圍授權、核准保存政策及適當資料；不能拿合成 fixture 收案或訓練正式模型 |

## 2. 建置工具

- Git；Windows 可用 PowerShell 7。
- Flutter 3.41.9 stable、Dart 3.11.5（以交付驗證為準），沿用專案 lockfile。
- JDK 21、Android SDK Platform 36、Build Tools 36.1.0；手機／TV minSdk 24。
- Android Studio 可安裝 SDK／模擬器；首次使用完成 `flutter doctor --android-licenses`。
- 手機完整手部功能請用 ARM 實機（arm64-v8a／armeabi-v7a）。本版 MediaPipe 0.10.9 JNI 未提供 x86_64；x86_64 可用於 RTMPose／TV body 測試，但不能拿它驗收手機手部骨架。ONNX native 已包含上述三個 ABI。
- 後端：JDK 21、Maven 3.9.x、Spring Boot 3.2.0（不必自行升版）。
- 資料庫：MySQL 8.4 LTS（先前環境為 8.4.11）、utf8mb4、UTC。
- ML 工具：Python 3.12 以上及獨立 venv；依 `ml/requirements-body.txt` 安裝，不改全域 Python。
- Pi：相容 IMX500 的 Raspberry Pi、AI Camera、Raspberry Pi OS 與官方套件；本輪不自動修改設備。

檢查：

```powershell
flutter --version
flutter doctor -v
java -version
mvn -version
python --version
```

若 Pub 快取缺失，先 `flutter pub get --enforce-lockfile`；若檔案被外部清理導致仍缺失，再修復快取。不要直接刪除整個專案或任意升級依賴。

首次建置手機／TV 請依序完成，不同時啟動兩個 Release build：既有 ZEGO 外掛的原生 SDK 下載／解壓共用 Pub 快取，平行首次下載可能發生 sdk.zip 被另一個建置移除的競爭。完整 SDK 就緒後再建置另一版，不必升級或修改外掛。

## 3. 下載與核對來源

```powershell
git clone https://github.com/Yang20040522/tkuim_project.git
cd tkuim_project
git switch master
flutter pub get --enforce-lockfile
```

重現本交付版時，從 Release 的 `release-manifest.json` 取得 mobile／tv／backend Commit，切換該版本或使用對應來源 ZIP。不要只假設最新分支等於本交付版本。

後端可下載 Release 的 backend-source ZIP，或：

```powershell
git clone https://github.com/Andrew05049487/trianing-system.git
```

後端版本固定於交付 manifest；本輪沒有替你變更正式後端環境。

## 4. 建立新的 MySQL 資料庫

完整說明與原版 DDL 在 [delivery/database](delivery/database/README.md)。以下僅限**新建的空資料庫**，管理帳號與一般 App 帳號分開。

以 `mysql --user=root --password` 互動輸入管理密碼，不把密碼放命令列或 Git。在 MySQL 執行：

```sql
SELECT VERSION();
SHOW DATABASES;
CREATE DATABASE rehabassist CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
USE rehabassist;
```

如果同名資料庫已存在，停止確認；不要 DROP 或覆寫。由前端 Repo 根目錄啟動 MySQL client，再逐份執行：

```sql
SOURCE delivery/database/mysql/V001__main_schema.sql;
SOURCE delivery/database/mysql/V002__research_schema.sql;
SOURCE delivery/database/mysql/V003__custom_pose_rules.sql;
SOURCE delivery/database/mysql/V004__body_attempt_research.sql;
SOURCE delivery/database/mysql/V005__body_review_resample.sql;
SOURCE delivery/database/mysql/V006__body_review_v4_check.sql;
SOURCE delivery/database/mysql/seed_default_exercises.sql;
SOURCE delivery/database/mysql/verify_final_schema.sql;
```

每份成功才執行下一份；不要加 `--force`，不要關 FK 檢查。DDL 會隱含提交，不能靠 ROLLBACK 撤回建表。這些檔案不是 Flyway 自動執行，也不是可無限重跑的腳本。Seed 不覆蓋同名動作，ID 由 DB 產生，不是 Flutter list index。

建立本機 App 帳號可使用 MySQL 自動產生密碼，並在私密終端保存輸出：

```sql
CREATE USER 'rehab_app'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
GRANT SELECT, INSERT, UPDATE, DELETE ON rehabassist.* TO 'rehab_app'@'localhost';
```

遠端部署須由 DB 管理者依實際來源主機設定帳號、TLS／私網及防火牆；不要直接開放 3306 給全網。遷移另用具必要 DDL 權限的帳號。

**已知缺口：V004 的 CHECK 只接受 v3／standing_knee_raise，目前後端也支援 v4 多動作 body review。本交付另附 V006 擴充 CHECK，但尚未在實際 MySQL 執行；必須先隔離驗收才能聲稱 v4 重建完成。** 本交付不擅自修改 Lab／正式 DB，研究收集預設關閉。

## 5. 後端環境變數與啟動

必要設定如下；請在自己的終端以環境變數或部署 Secret 設定，勿填入 README 或原始碼。

| 變數 | 意義 |
|---|---|
| DB_URL | JDBC URL，例如 `jdbc:mysql://127.0.0.1:3306/rehabassist?connectionTimeZone=UTC&forceConnectionTimeZoneToSession=true` |
| DB_USERNAME／DB_PASSWORD | 只有指定 Schema CRUD 的 App 帳號 |
| CUSTOM_EXERCISE_IDENTITY_SECRET | 至少 32 bytes 的獨立隨機秘密；映射 `custom.exercise.identity-secret`，所有副本必須一致 |
| PASSWORD_RESET_SECRET | 密碼復原 HMAC 秘密，獨立於上項且不公開 |
| GOOGLE_OAUTH_WEB_CLIENT_ID | 後端實際讀取 `google.oauth.web-client-id`；與 Flutter Server/Web Client ID 對應 |
| RESEND_API_KEY／RESEND_FROM | Resend HTTPS 寄信；sender 需符合該帳號／網域限制 |
| PORT | 本機預設 8080；Render 使用其提供的 PORT |
| RESEARCH_COLLECTION_ENABLED | 一般安裝保持 `false` |
| RESEARCH_CONSENT_VERSION／RESEARCH_HAND_CONSENT_VERSION | 啟用研究時必須一致且有有效保存政策，不能只設 true |
| RESEARCH_INITIAL_MANAGER_* | 受控一次性初始化；不在一般安裝預設填值，不公開管理者帳號 |

密碼可用 PowerShell 互動讀取：

```powershell
$env:DB_URL='jdbc:mysql://127.0.0.1:3306/rehabassist?connectionTimeZone=UTC&forceConnectionTimeZoneToSession=true'
$env:DB_USERNAME='rehab_app'
$dbSecret = Read-Host '輸入自己的 MySQL App 密碼' -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new('', $dbSecret).Password
$env:RESEARCH_COLLECTION_ENABLED='false'
# HMAC 與第三方服務設定請由自己的安全儲存來源注入，不共用範例密碼。
mvn test
mvn package -DskipTests
java -jar target/trainingsystem-0.0.1-SNAPSHOT.jar
```

不得將缺少 HMAC Token 的登入視為完整設定。後端必須保持 `ddl-auto=validate`、`spring.sql.init.mode=never`。啟動時若缺欄或型別不符，停止核對 Migration，不要改成 update。

後端同時存在根目錄與 resources 的 application.properties；Spring 外部設定會覆蓋內嵌設定。請確認實際啟動工作目錄，優先使用環境變數保持一致。不要自行複製帶私人設定的檔案。

帳密登入：`POST /api/auth/login`；聊天採既有 `/ws/chat` STOMP WebSocket。反向代理必須支援 HTTPS／WSS 升級與長連線。

若直接下載 Release 的 `rehabassist-backend.jar`，同樣先設定上述環境變數及 MySQL，再執行 `java -jar rehabassist-backend.jar`，不必先跑 Maven；JAR 不是內含資料庫的一鍵安裝包。

## 6. 手機編譯與安裝

在手機 master 工作目錄：

```powershell
flutter pub get --enforce-lockfile
flutter test test/core/api_config_validation_test.dart
flutter build apk --release --dart-define=API_BASE_URL=https://你的後端網域
```

產物：`build/app/outputs/flutter-apk/app-release.apk`。目前原碼預設新後端為 `https://rehabassist-backend.onrender.com`，不是你自行重建的伺服器；若部署自己的後端，必須重建並帶入自己的網址。

Google 登入還需建立對應 Android package／SHA 憑證的 Android OAuth Client，及 Server/Web OAuth Client；用 `--dart-define=GOOGLE_SERVER_CLIENT_ID=你的WebClientID` 建置並對應後端。一般帳密登入不依賴 Google 設定。

```powershell
adb devices
adb -s 手機序號 install -r release/rehabassist-mobile.apk
```

或下載 Release APK，在手機允許該下載來源安裝後開啟。遇簽章不一致不可直接覆蓋；先匯出需保留的本機研究樣本，再由使用者決定是否卸載。不要用 adb clear 清掉患者資料。

上面的 adb 範例假設已把下載的附件存到專案根目錄 `release/`（可自行建立）。若存放在其他位置，請替換成 APK 的完整路徑；Git clone 不會自動下載 Release 二進位附件。

## 7. Android TV 編譯與安裝

建立獨立工作目錄，不覆蓋手機：

```powershell
git worktree add ../rehabassist-tv codex/android-tv-client
cd ../rehabassist-tv
flutter pub get --enforce-lockfile
flutter test test/core/api_config_validation_test.dart test/features/tv/tv_client_test.dart
flutter build apk --release --dart-define=TV_CLIENT=true --dart-define=API_BASE_URL=https://你的後端網域
```

TV worktree 的 `build/app/outputs/flutter-apk/app-release.apk` 才是 TV 產物。交付附件有明確 mobile／tv 檔名，勿混用。用指定 TV 序號安裝，不要對手機安裝 TV APK。

兩版本目前沿用同一 package `com.example.flutter_body`；**不能在同一台 Android 裝置並存**。此交付未為了共存擅改 package、OAuth 或既有資料。

保留 Leanback Launcher、橫向與 touchscreen 非必要。現行 Release 使用專案原有 Debug certificate，適合展示安裝，不等於正式商店簽署；正式發布須自行保管 production keystore。沒有自動建立新 keystore 或變更 R8 設定。

## 8. Pi 相機（選用，僅 TV 全身）

使用 TV 分支 `tools/pi/camera_server.py`。官方 IMX500 安裝方式見 [Raspberry Pi AI Camera 文件](https://www.raspberrypi.com/documentation/accessories/ai-camera.html)。

在**自行準備的新 Pi**，先依官方文件確認相機／OS 相容性；需要的套件包含官方 `imx500-all`、Picamera2、Pillow、NumPy、websockets。不要用 pip 覆蓋系統 Picamera2。程式預設模型為：

```text
/usr/share/imx500-models/imx500_network_ssd_mobilenetv2_fpnlite_320x320_pp.rpk
```

啟動：`python3 tools/pi/camera_server.py`，既有 WebSocket 埠 8765。TV 填入自己的 Pi IPv4。一般客戶端接 JPEG；edge-v1 客戶端另收到 ROI metadata。Pi 不儲存本輪相機畫面，TV 執行 RTMPose。

不要拿 legacy PiHandSource 建立 TV hand ML。既有團隊 Pi 的 hotspot、網路、服務與密碼不屬交付設定範本，不自動修改；服務化／開機啟動與實機相機驗收仍需設備管理者。

## 9. Docker／Render（選用）

後端 Dockerfile 採 Maven 多階段、Java 21 與 Tailscale userspace；預設要求 `TS_AUTHKEY`、DB 變數及私網 MySQL可達。若只測本機資料庫，先用前述直接 JAR，不要把缺 Tailscale 的 Docker 啟動失敗誤判為資料庫壞掉。

由自己的 tailnet 管理者提供 `TS_AUTHKEY`；用 `TS_DB_HOST`／`TS_DB_PORT` 對應自己的 DB，JDBC URL 主機必須一致。程式使用 loopback SOCKS5 1055，無須 TUN／NET_ADMIN；HTTP PORT 仍由 Render 注入。原 entrypoint 有啟動期限及有限 JVM 記憶體設定。

在自己的後端 clone：`docker build -t rehabassist-backend .`，設定 Secret 後再執行。Render 新建 Docker Web Service 時選**後端** Repo，先完成 DB schema、帳號與私網連線，再部署並檢查 JPA validate 成功。不要以網頁 404 判定無法運作，專案未提供 actuator health endpoint；以啟動日誌及既有 API 驗證。

本次交付不更動任何 Render 設定、不部署服務、不執行正式 Migration。Cloudflare Worker 原碼尚未隨專案交付，獨立 AI 助手部署需團隊補交；不要把 Gemini key 放 Flutter。

## 10. ML 工具與驗證

```powershell
python -m venv .venv
& .venv/Scripts/python.exe -m pip install -r ml/requirements-body.txt
flutter test test/features/rehab_ml/body_v3_ml_parity_test.dart
& .venv/Scripts/python.exe -m unittest discover -s ml/tests -v
```

手機 hand v2／legacy body v1 使用 `ml/train.py`；body v3 使用 `ml/train_body.py`，完整命令、標註與治理契約見 `ml/LABELS.md`、`ml/BODY_V3_README.md`。v4 多動作 review 不是已訓練的通用 classifier。

本交付只提供 synthetic fixture；**不提供真實專業標註資料與可核准啟用的模型**。請勿為通過訓練而偽填治理核准或以假資料報準確率。

## 11. 安裝後最小檢查

1. 後端啟動且 JPA validate 成功、exercise catalog 非空。
2. 自己註冊患者與治療師，分別登入，綁定患者。
3. 指派一個預設／自訂動作並安排計畫，患者重新載入。
4. 手機允許相機，確認全身／手部骨架、計次、歷史。
5. 已綁定雙方測文字聊天及已讀；視訊需 ZEGO 網路與設定正常。
6. TV 登入同一患者，設定 Pi IP，確認全身追蹤；不要以手機成功代替 TV 驗收。
7. 研究預設關閉時一般復健仍可使用；正式研究需另行核准並解決已列 schema 缺口。

無兩台設備、私網／DB 權限、第三方帳號時，該項應標 NOT RUN／BLOCKED，不要憑 APK BUILD SUCCESS 宣稱端到端通過。
