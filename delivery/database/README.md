# MySQL 資料庫重建交付

## 來源與用途

V001～V005、預設動作 seed 及舊版 validate_schema.sql 是後端 main `5130d5cd4a7e99932865bd58fd430890fe51405a` 的原版檔案副本，逐檔 SHA-256 記錄在 [SOURCE_MANIFEST.json](../SOURCE_MANIFEST.json)。沒有資料庫 dump、帳號密碼、正式研究樣本或現有資料列。

V006 是本次新提供的**交付相容補丁**，不是已部署後端 Migration。它只擴充既有 CHECK 以接受服務已支援的 body v4，保留 v3 原限制；不新增帳號、不改同意、不啟用收集。**尚未在實際 MySQL 執行，不可把靜態檢查當作部署驗收。**

## 執行順序

依 INSTALL 的方式先建立自己的全新空 Schema，再在該 Schema 中逐份手動執行：

1. V001__main_schema.sql：18 張一般表。
2. V002__research_schema.sql：11 張研究表。
3. V003__custom_pose_rules.sql：CUSTOM poseMeasurementRules JSON。
4. V004__body_attempt_research.sql：body v3 metadata。
5. V005__body_review_resample.sql：重採樣與審核 disposition。
6. V006__body_review_v4_check.sql：交付新增的 v4 CHECK 相容補丁（先隔離驗收）。
7. seed_default_exercises.sql：11 個原始碼核對過的預設動作名稱；DB 自行給 ID。
8. verify_final_schema.sql：唯讀 metadata 數量與表名核對。

禁止對既有業務庫重跑 V001／V002；禁止用 --force、關 FK、ddl-auto=update 掩蓋錯誤。DDL 隱含提交，請先備份。V006 含 DROP CHECK／ADD CONSTRAINT，但沒有 DROP TABLE、DELETE 或欄位刪除；仍須由具相應 ALTER 權限的管理者審查，不交給一般 CRUD App 帳號自動執行。

## 全部 29 張表

| 分類 | 表名 |
|---|---|
| 帳號／關係 | users、user_bindings、friend_requests、friendships、password_reset_requests |
| 動作／指派 | exercise、exercise_result、custom_rehab_exercises、custom_exercise_assignments、exercise_assignments |
| 計畫 | rehab_plans、rehab_plan_items |
| 聊天 | chat_conversations、chat_messages |
| 紀錄／圖片／影片 | training_history、training_history_video、training_session_results、user_avatars |
| 研究同意／樣本 | research_consents、research_samples |
| 標註／版本／審計 | research_annotations、research_annotation_revisions、research_audit |
| 研究授權 | research_grants、research_review_requests、research_grant_audit |
| 匯出／保存 | research_export_audit、research_retention_policies、research_retention_events |

預期最終基準：29 表、257 欄（含 2 generated columns）、34 FK、18 CHECK；V006 替換一個 CHECK，數量不變。MySQL 另會建立 FK 支援索引，不可只用索引數相同宣稱結構一致。

原始 schema／Entity 詳細盤點仍在後端 docs/database-rebuild/01～10 文件。SQL Server 舊腳本不是 MySQL 初始化路徑。

## 驗證邊界

- 本輪靜態盤點工具：`python tools/delivery_schema_check.py`，只讀檔、不連 DB。
- `validate_schema.sql` 是原版 **V001／V002 基準** metadata 核對，不涵蓋 V003 以後；完整套用後不能把其 EXTRA_COLUMN 訊息當遷移失敗。
- 後端原版 validate_static.py 的 Entity 檢查遇現行 LONGTEXT 映射會 TypeError；本次保留原始檔、不捏造 PASS，交付工具另行只做明確的 DDL 計數。
- V001～V005 過去的實機結果是歷史證據，不是本輪 V006／新環境驗收。Hibernate validate 亦不保證 CHECK 能接受所有樣本。
- 本輪未連 Lab、未執行正式 SQL。V006 真實 MySQL、Hibernate 啟動及 v4 CRUD 均列待驗收。
- 正式研究需有效同意、範圍授權及核准保存政策，預設 RESEARCH_COLLECTION_ENABLED=false；勿使用固定 Demo manager 帳密。

若要驗收：在隔離 DB 跑全部 SQL，核對表名／欄位／FK，再啟動後端做 v1 body、v2 hand、v3 body、v4 review、重採樣／匯出測試，最後由 DB 管理者決定正式遷移時機。
