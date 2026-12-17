# RehabAssist 專題交付候選版

繁體中文說明：README.md、INSTALL.md、USER_GUIDE.md；完整結果與限制見 docs/DELIVERY_STATUS.md。

## 附件

- rehabassist-mobile.apk：手機患者／治療師 App。
- rehabassist-tv.apk：Android TV 患者 App（只處理全身復健／Pi Camera）。
- rehabassist-backend.jar：Spring Boot 可執行 JAR，需自行設定 MySQL／環境變數。
- rehabassist-backend-source.zip：後端來源快照，不含 .local／憑證／正式資料。
- rehabassist-tv-source.zip：TV 來源快照；手機來源可用本 Release 自動提供的 Source code。
- rehabassist-database-and-synthetic-data.zip：V001～V005 原版、V006 相容補丁、seed、唯讀驗證與合成格式範例。
- release-manifest.json／SHA256SUMS.txt：精確來源 Commit、檔案大小與 SHA-256。

## 重要邊界

保留既有系統功能與 ZEGO 展示設定，不以憑證清理停用視訊。這不是正式金鑰管理方案，也不附任何本機登入／DB 憑證。

V006 是為現行 body v4 與舊 CHECK 不相容新增的交付補丁，尚未實際 MySQL／Hibernate／全流程驗收；請先隔離驗證，不直接套用正式 DB。沒有部署 Render、變更 Lab DB 或啟用研究收集。

公開資料只有合成測試範例，沒有正式受試者資料、專業標註資料集或核准的 ML 模型。AI Worker 部署原碼仍需團隊補交。第三方服務設定、素材授權、production signing 與實機驗收由環境擁有者確認。

手機與 TV 均沿用 com.example.flutter_body，請安裝在不同裝置。現有 Debug certificate 僅供展示測試，不是正式商店簽章。

已知 Flutter 歷史失敗、資料庫與設備未驗項目均完整記錄，不宣稱全測試／全環境 PASS。
