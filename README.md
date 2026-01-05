📌 專案名稱

Song Recommendation & Revival Decision System

📖 專案簡介

本專案是一套以資料為基礎的歌曲推薦與復刻決策系統，
用於支援活動排歌、主題企劃與復刻選曲等情境。

系統透過 加權隨機抽樣（Weighted Random Sampling） 與 時間衰減評分模型，在「公平性、熟悉度與新鮮感」之間取得平衡。

🎯 核心功能
隨機推薦不重複歌曲（活動用）

一次推薦固定數量歌曲（10 首）
採用 加權隨機抽樣，非純隨機

權重依據：
歌曲使用次數
標籤屬性（如搞笑、氣氛曲）

保證推薦結果不重複，且仍保有隨機性
適用於「允許復刻、但不希望每次都出現同樣歌曲」的活動場景

🧠 設計理念

❌ 避免線性累積造成分數爆炸
❌ 避免「最久沒用的永遠最優先」的直覺錯誤
✅ 強調 可解釋的推薦結果
✅ 邏輯模組化，方便調整權重與條件

🛠 技術架構

Language: Python
Backend Logic: Service-based Design
Database: SQL（ORM 管理）

Algorithm:
Weighted Random Sampling
Scoring & Ranking System
Time Decay Model

📦 適用場景

活動排歌系統
內容推薦與復刻規劃
歌曲／影片／內容使用歷史分析
編輯或策展輔助工具

🚀 未來擴充方向

API 化推薦結果（FastAPI）
管理後台顯示推薦原因（Explainable Recommendation）
不同活動類型的權重模板
Tag 分群與限制比例控制
