# 專題交付進度（2026-12-17）

## 版本與原則

- 手機基準 master：68b80a63a1927f6afe214dc7ad03727ada0408ae，起始乾淨。
- TV 基準 codex/android-tv-client：91176fea9dd2899fb686512b517dd6ac507ecef3；原七份桌面生成檔保留、不提交。
- 後端 main：5130d5cd4a7e99932865bd58fd430890fe51405a；僅讀與執行單元測試／打包，不改後端、不部署／連正式 DB。
- 擁有者最新指示：功能可用優先，可選擇性忽略第 7 點。保留原 ZEGO 展示設定；不公開本機登入／DB 憑證或真實資料集，不擅自重寫 Git 歷史。

## 已完成

- README、INSTALL、USER_GUIDE、資料庫／資料集說明及完整驗證限制。
- V001～V005／seed／baseline metadata SQL 與合成 fixtures 原版副本，11 檔 SHA-256 一致。
- V006 新增交付相容補丁處理 v4 CHECK；僅靜態驗證，尚未實際 MySQL，絕不聲稱已部署。
- 手機 API 測試舊網址斷言修正；聚焦 31/31 PASS、最終完整 625 PASS／7 個既有 FAIL。
- TV 聚焦 96/96 PASS、Python ML 73/73 PASS、交付工具 6/6 PASS。
- Maven 340 發現：307 PASS／33 opt-in DB SKIP／0 failure/error；package PASS。
- scoped analyze 0 issues；full analyze 54（0 error／8 warning／46 info）。
- 手機與 TV Release 實際建置成功；APK 解析、Debug certificate 簽章、模型封裝及支援 ABI 核對。
- 修復乾淨手機 Release 缺 flutter_native_splash 連結；單行採 TV 既有作法，不改 R8／模型／套件版本。
- 初次 SDK／Pub 缺檔、ZEGO 共用快取競爭及 splash build failure 日誌保留，不捏造一次即通過。
- 自動 Gradle HTML 報告移出版本控制，本機原檔保留；原七份 TV 生成檔不動。
- GitHub GCM/API 權限已核對，可 push；Token 未寫入檔案或日誌。
- 階段 Commit：master 9ba26ac；TV 2616170。最終版本以 Release manifest 為準。

## 收尾順序

1. 將最後建置修復／驗證紀錄中文提交。
2. tools/package_delivery.py 打包 APK、JAR、兩份來源 ZIP、資料庫／合成資料 ZIP、manifest／SHA256SUMS；逐檔核對。
3. 正常 fast-forward push master／TV；tools/publish_delivery_release.py 先 Draft 上傳，再公開候選版並核對資產。
4. 實測公開下載路徑／大小／GitHub digest；不要公開實際患者資料。
5. 清理僅本輪產生、已不需使用的測試 venv 及與最終附件 hash 相同的中間 APK，移回收筒以便復原；保留 release/ 最終附件及既有 Debug／ML 截圖／共用 SDK。

## 不要重做／需人工事項

- 不訓練或偽造正式模型，不把 synthetic 當正式研究資料。
- 不部署 Render、不碰 Lab／Production／Pi 網路或啟用研究收集。
- MySQL V006／Hibernate／CRUD 真機、外部 Worker 原碼、專業資料集、第三方授權及 production signing 尚待確認。
- flutter devices 本輪無 Android 連線，不把歷史實機截圖或 APK BUILD SUCCESS 寫成新實機 PASS。
- 未經確認不覆蓋 GitHub 已存在的公開同名 Release／附件。
