# 資料集交付範圍

**本資料夾全部為原始碼既有的合成測試 fixture，不是真實受試者資料或專業標註訓練資料。沒有可宣稱準確率的正式模型。**

| 檔案 | 用途／來源 |
|---|---|
| body_attempt_v3_synthetic.json | test/fixtures 同名合成 body v3；測試時序／契約，不代表臨床合格動作 |
| body_v3_parity.json | Dart／Python 特徵數值一致性測試 |
| g5_hand_motion.json | ml/tests/fixtures 的 MediaPipe Hand 動作特徵測試資料；不是任意可上傳的已核准樣本 |
| labels_template.csv | 空白標註欄位範本；填入前須由專業者確認定義，不自行補假標籤 |

原檔路徑、雜湊與來源版本見 ../SOURCE_MANIFEST.json。ML 工具與完整契約在根目錄 ml/、ml/LABELS.md、ml/BODY_V3_README.md。

## 模態隔離

- Hand：MediaPipe 21 點、schema v2、四項手部動作獨立定義／特徵。
- Body legacy v1／body v3：RTMPose；body v3 保留畫面尺寸與座標轉換版本，用於明確的 2D 特徵。
- Body review v4：多動作審核資料，不代表已有對應通用 ML classifier。
- Source 必須區分 phone 與 tv_pi；TV／Pi 不做正式 hand 研究。
- 不以 landmarks 這個共同名稱合併不同 schema、特徵順序或模型。

## 真實資料缺口

尚未提供可公開發佈、經專業獨立審核且具適當同意／保存政策的真實資料集。私人 ml/data、ml/datasets、ml/artifacts、後端資料庫、研究匯出、裝置截圖／相機影像都不加入公開附件。

後續需透過既有授權管理匯出流程取得有效 APPROVED 資料，核對撤回／到期、專業動作定義與治理，再按受試者分組訓練。不要把本資料夾樣本、DEMO 展示狀態或工程測試分數當成正式研究成果。

## 如何確認附件完整

在專案根目錄執行：

```powershell
python tools/delivery_schema_check.py
python tools/delivery_audit.py --repo . --allow-embedded-zego
```

SHA-256 與來源副本由 tools/prepare_delivery.py 產生。重新準備附件只會讀既有原版檔案與測試 fixture，不會查資料庫或訓練模型。
