# 台股看盤終端機

Bloomberg 風格的台股每日收盤資料終端機，部署於 GitHub Pages：
<https://royzeng0317.github.io/taiwan-stock-terminal/>

黑底琥珀色介面，支援手機瀏覽，紅漲綠跌（台灣慣例）。

## 功能

- **MAP**：成交值前 40 名熱力圖（區塊大小約依成交值、顏色深淺依漲跌幅）與成交值排行表，點選任一檔查看走勢。
- **GP**：個股近一年日 K 線圖，含 MA20／MA60 均線與成交量，滑鼠或手指觸碰可查看每日開、高、低、收與成交量，並顯示 52 週高／低。
- **FA**：本益比（P/E）、殖利率、股價淨值比（P/B），與當日市場中位數並排比較。
- 搜尋支援股票代號與中文名稱部分比對，並提供即時建議清單。

## 指令

在上方指令列輸入（不分大小寫）：

| 指令 | 說明 |
| --- | --- |
| `MAP` | 成交值熱力圖與排行（預設畫面） |
| `<代號> GP` 或 `<代號>GP` | 個股走勢圖，例：`2330 GP` |
| `<代號> FA` 或 `<代號>FA` | 個股估值，例：`2330 FA` |
| 直接輸入代號或名稱 | 開啟該股走勢圖，例：`2330`、`台積電` |
| `HELP` | 指令說明 |

手機上也可以直接點 MAP／GP／FA 按鈕切換畫面。

## 資料來源與更新機制

- 資料來源：臺灣證券交易所（TWSE）OpenAPI 的 `STOCK_DAY_ALL`（每日收盤行情）與 `BWIBBU_ALL`（本益比、殖利率、股價淨值比）。
- 由於 TWSE OpenAPI 未提供 CORS 標頭，瀏覽器無法直接讀取，因此由 GitHub Actions 在每個交易日收盤後（台北時間 15:45）執行 `scripts/fetch_market.py`，將資料寫入 `data/market.json` 並重新部署 GitHub Pages；推送到 `main` 分支或手動觸發 workflow 時也會更新。
- GP 的歷史走勢由瀏覽器直接向 TWSE 歷史查詢（`www.twse.com.tw/exchangeReport/STOCK_DAY`）逐月取得近 13 個月資料後繪製，不經過本站伺服器。

## 限制

- 僅提供**每日收盤資料，非即時報價**；盤中價格不會即時更新。
- 僅涵蓋**上市股票**（不含上櫃、興櫃）。
- 本站**不能下單**，也**不構成投資建議**；估值與漲跌資訊僅供參考，請自行評估風險。
- TWSE 資料若延遲或查詢失敗，畫面會顯示資料日期或「資料暫缺」，不會以推估數字替代。

## 專案結構

```
index.html                    單頁終端機（內嵌 CSS/JS，無外部 CDN）
data/market.json              每日市場資料（由腳本產生）
scripts/fetch_market.py       抓取 TWSE OpenAPI 並產生 market.json（僅用 Python 標準函式庫）
.github/workflows/deploy.yml  每日抓資料、提交並部署 GitHub Pages
```
