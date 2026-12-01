# 神魔之塔 背包圖鑑＋組隊模擬器

單一網頁工具：
- 用健檢中心的 UID＋活動驗證碼匯入自己的背包（只存在自己的瀏覽器）
- 依屬性／種族／系列／對策瀏覽角色，查看主動、隊長、隊伍、龍刻技能
- 組隊模擬器：選隊長、成員、戰友，彙整對策並判斷隊伍技發動條件，列出可補的對策卡（灰色＝未持有）

## 資料來源
- 角色與技能：[tos-tools](https://github.com/tinghan33704/tos-tools)
- 卡片基本資料與背包：[神魔健檢中心](https://checkup.tosgame.com/)

GitHub Actions 每天台灣時間 04:17 自動抓最新資料重建網頁，也可以在 Actions 頁面手動執行「Build and deploy」。

## 本機建置
```
node scripts/fetch_data.mjs        # Node 18+
python3 build.py --public --out index.html
```
