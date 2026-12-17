# 專題交付驗證與限制（2026-12-17）

## 結論

本次交付是**可重現來源、文件與可安裝 APK 的交付候選版**，不是「所有環境、所有功能均已重新實機驗收」。正常功能程式保持原樣，未重構辨識／計次／聊天或更動正式後端設定。

- 手機基準：master 68b80a63a1927f6afe214dc7ad03727ada0408ae。
- TV 基準：codex/android-tv-client 91176fea9dd2899fb686512b517dd6ac507ecef3。
- 後端來源：main 5130d5cd4a7e99932865bd58fd430890fe51405a。
- 最終來源 Commit 與附件雜湊請以 Release 的 release-manifest.json／SHA256SUMS.txt 為準。
- Release：已公開 [delivery-2026.12.17](https://github.com/Yang20040522/tkuim_project/releases/tag/delivery-2026.12.17)，為交付候選版；不可把此狀態誤認為全部實機／正式 DB 均已驗收。
- Release 程式／來源鎖定 master 06b97ae、TV 2616170、backend 5130d5c；後續主分支僅補發佈驗證紀錄，不改既有標籤或附件。

## 已執行的驗證

| 項目 | 本輪結果 |
|---|---|
| 既有功能程式 | 保留；僅修正手機 API 測試仍期待舊網址的斷言 |
| 手機聚焦 API／Dashboard／導航／通話生命週期 | 31/31 PASS |
| 手機完整 Flutter 測試 | 修正前 624 PASS／8 FAIL；修正 API 斷言後最後完整執行 **625 PASS／7 FAIL** |
| TV 聚焦 API／TV／body 契約與模型備援 | 96/96 PASS |
| Python ML 測試 | 73/73 PASS；僅工程／合成測試，無正式模型訓練 |
| Maven test | 340 發現，307 PASS、33 SKIPPED、0 failure/error；真實 DB 測試未啟用 |
| Maven package -DskipTests | PASS；產生對應版本可執行 JAR |
| DDL 靜態形狀核對 | 29 表／257 欄／34 FK／18 CHECK／2 generated columns |
| 原始 DDL／合成 fixture 複製 | 11 個來源檔逐檔 SHA-256 一致 |
| Dart scoped analyze | 修改的 API 測試檔 0 issues |
| Flutter full analyze | 54 項（0 error／8 warning／46 info），未跨範圍清理歷史提示 |
| 後端原 validate_static.py | FAIL：現行 LONGTEXT Entity 映射遇 TypeError；保留原始檔與失敗，不冒稱通過 |
| 真實 MySQL／Hibernate 啟動／v4 CRUD | NOT RUN；本輪未提供新的隔離 DB 管理驗證環境 |
| Lab／Production DB 與 Render 部署 | NOT RUN；沒有執行任何正式 Migration／部署／收集啟用 |
| 手機／TV Release 與 APK 簽章 | 兩者 PASS；手機補上既有 splash 插件的 Release 連結後成功，未改 R8／模型／套件版本 |
| 模型／ABI 封裝 | ONNX 三 ABI 與 model assets 已核對；MediaPipe JNI 僅 ARM，手機 hand 不以 x86_64 驗收 |
| 本輪 Android／Pi 實機端到端 | NOT RUN；flutter devices 無 Android 手機／TV 連線，歷史截圖不作為本次新驗收 |
| GitHub Release | 8/8 附件已公開，匿名下載路徑／大小／GitHub SHA-256 均 PASS；見 DELIVERY_PUBLICATION_RECEIPT.json |
| 清理 | 本輪 4 份重複中間 APK、2 份校驗檔與 Python 測試 venv 移至回收筒，共 2.39 GiB；非永久刪除 |

最終安裝包集中於本機 release/rehabassist-mobile.apk、release/rehabassist-tv.apk，並有公開 Release 下載。build/ 下與最終附件 hash 相同的重複 APK 已清理，可依 INSTALL 重建；既有 Debug、16 張 ML 截圖、模型與共用 SDK 未刪除。最終附件清理後重新核對 SHA-256 仍一致。

## 七項既有 Flutter 測試問題

完整測試中下列七項未因交付整理而修改：

1. account_info_screen_test：Google／email／帳號 ID 顯示；AppSession ZEGO 800ms pending timer。
2. 同檔帳號 ID 更新：相同 pending timer。
3. account_recovery_therapist_registration_test：治療師註冊成功；相同 pending timer。
4. friend_management_screen_test：friend code 同步；相同 pending timer。
5. training_result_history_page_test：治療師 selected-patient fixture／請求範圍斷言。
6. patient_training_videos_card_test：既有已完成次數／播放文案斷言。
7. dual_screen_assisted_training_ui_test：IP 欄位 finder／既有版面測試。

它們已有 BODY_RESEARCH_ROUND3／4／5 等文件紀錄；仍以本輪日誌為結果，不把曾經記錄當成本次通過。新找到第八項是 API default 測試的舊網址，已修正為 App 實際網址並聚焦驗證。

另有一次測試因本機 Flutter/Pub 快取遺失、缺 async／characters／flutter_lints 而無法編譯；以 enforce-lockfile 補回依賴後才執行上表完整測試。沒有升級 Flutter 或專案 lockfile，也沒有刪測試來製造 PASS。

首次建置亦發現 ZEGO 共用原生 SDK 快取競爭（sdk.zip 已被另一個建置解壓移除）；SDK 就緒後重試。手機乾淨 Release 隨後因 GeneratedPluginRegistrant 引用 flutter_native_splash、但 Release 缺該 dependency 而失敗；沿用 TV 原有的單行 releaseImplementation 設定修復。兩次失敗日誌均保留，沒有透過關 minify／刪插件繞過。

本輪環境：Flutter 3.41.9／Dart 3.11.5、JDK 21、Maven 3.9.16、Python 3.13.5。Python 獨立測試 venv 依既有 requirements 安裝，測完可移除；不影響共用 SDK。

## 資料庫重建：需要特別注意

V001～V005 是後端原版。V004 只接受 schema v3／standing_knee_raise，但現行服務亦寫入 v4 body review。本次提供新的 V006 CHECK 相容補丁，不回頭改 V001～V005、不刪資料、不自動執行。

V006 仍需在隔離 MySQL 8.4 執行並驗證 v3／v4／低權限／重試／審核／重採樣；不能用 DDL 數量或 H2 測試代替。一般 CRUD App 帳號不應具自動遷移權限。部署前先備份、由管理者審查，再執行 Hibernate validate 與功能驗收。

## 權限、外部服務與資料缺口

- 真實專業標註 ML 資料集：未提供；公開附件只有 synthetic fixtures／空白標註範本。
- 正式動作品質模型：未提供；裝置端骨架模型不等於本專題已核准品質分類模型。
- Worker：Flutter 有 Cloudflare 呼叫端，但兩個 Repo 未含原 Worker 部署原始碼；獨立 AI 助手仍需團隊補交。
- Google／Resend／ZEGO／Tailscale／正式簽署：均須各環境擁有者自行提供／驗證合法設定與服務配額，文件不提供共用帳密。
- 為功能優先，依本輪擁有者指示保留原有 ZEGO 展示設定。掃描會明列該既有例外，不宣稱沒有任何金鑰；歷史撤銷／輪替與正式 server-issued token 仍為後續事項。
- 其他追蹤文字未由本輪掃描發現已定義的私鑰／Token 模式，但 regex 不是全面 PII／Git 歷史審計。
- 第三方模型、GLB、音效與示範影片的來源／再散布授權待團隊確認；沒有擅自新增 MIT／醫療／研究倫理認證。
- 手機與 TV package 相同，應安裝到不同裝置；目前沿用 Debug certificate，不是正式商店 keystore。
- TV 原七個未提交的桌面生成檔保留；不納入本次交付 Commit 或聲稱工作樹全乾淨。

## 驗證日誌與可重跑入口

本機忽略追蹤的日誌：
- .dart_tool/delivery-flutter-environment-failure.log
- .dart_tool/delivery-flutter-full.log
- .dart_tool/delivery-flutter-full-final.log（最後完整執行）
- .dart_tool/delivery-focused-final.log
- .dart_tool/delivery-python-tests.log
- TV .dart_tool/delivery-tv-tests.log
- 後端 target/delivery-maven-test.log、delivery-maven-package.log

公開工具：
- python tools/delivery_schema_check.py
- python tools/delivery_audit.py --self-test
- python tools/delivery_audit.py --allow-embedded-zego
- python -m unittest discover -s tools -p test_delivery_tools.py -v
- tools/prepare_delivery.py：原版副本與 hash，不存取 DB。
- tools/package_delivery.py：白名單打包，不打包本機憑證／研究輸出。
- tools/publish_delivery_release.py：既有 GCM 授權，Token 僅在記憶體，先 draft 再上傳驗證後公開。
- python tools/verify_delivery_release.py：匿名驗證公開附件的 GitHub digest、大小及 4-byte Range 下載；不是重新完整下載所有大型檔案。

## 人工驗收／仍需擁有者處理

1. 在全新隔離 MySQL 套 V001～V006、seed、metadata 核對與 Hibernate validate。
2. 使用自建患者／治療師確認註冊、登入、綁定、指派、計畫、結果、圖片／影片與帳號刪除。
3. 手機與 TV 各自實機相機／骨架／計次，Pi 全身串流，兩台設備聊天／已讀／視訊。
4. 研究同意、授權、獨立審核、保存與到期政策、匯出及撤回；未完成前不宣稱正式收案。
5. 補 Worker 原碼與第三方服務設定、素材授權及正式 keystore。
6. 取得適當真實資料、專業標註及模型驗證後，才進行正式 ML 模型啟用。

本輪未擅自修改正式資料、網路、雲端設定或研究開關。
