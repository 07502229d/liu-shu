# 六叔 — 六合彩統計分析

六叔是一個六合彩統計分析工具：歷史攪珠結果存檔、冷熱號碼、走勢圖、ACSM 評分引擎、預算規劃。僅供資訊及娛樂參考，不構成投注建議或中獎保證。

**網站**：https://liushu.netlify.app ｜ **網頁版 App**：https://liushu.netlify.app/app/liu-shu/ ｜ **Android APK 下載**：https://github.com/07502229d/liu-shu/releases

## 網頁版（Netlify）

- 著陸頁 + 逐期攪珠結果頁（共 3,398 期，02/053 至最新一期），由 `scripts/build_site.py` 從數據檔自動生成
- 數據管線：`scripts/fetch_data.py`（東網查績王公開 API）→ `scripts/trim_data.py`（對齊 App 數據範圍、補回東網獨缺的 24/115）→ `site/data/draws.json`
- 每日更新：GitHub Actions 於每晚攪珠後（23:20 HKT）自動抓取新一期、重建頁面並提交，Netlify 隨即重新部署
- SEO：sitemap.xml、robots.txt、Open Graph 分享卡、逐期結果頁長尾搜尋

## 手機 Apps

數學模型版為可安裝的網頁 App（PWA）：

| 版本 | 內容 |
|---|---|
| 數學模型版 | 統計、冷熱、走勢、ACSM 引擎、預算規劃、自選對獎、幸運投注站 |

Android 安裝檔（APK）於本 repo 的 **Releases** 頁發布（下載：https://github.com/07502229d/liu-shu/releases ，最新版 v1.3）；iPhone 用戶請以 Safari 開啟網頁版並「加到主畫面」。

## 版權

© 2026 六叔 Liu Shu．版權所有。未經書面授權，不得複製、改編、反向工程或再分發本程式或其任何部分。網站及 App 發布版本之程式碼經混淆處理；攪珠結果等公開數據之事實本身不受版權保護，數據以馬會官方公佈為準。

## 免責聲明

本工具為獨立第三方產品，與香港賽馬會（HKJC）絕無任何官方合作、附屬、授權或業務關聯；「六合彩」、「Mark Six」之名稱及商標屬香港賽馬會所有。所有開獎號碼及派彩以馬會官方公佈為準。本工具不提供投注服務：不售賣彩票、不接受投注、不代客投注。僅供年滿 18 歲人士使用。賭博切忌沉迷，請量力而為；平和基金戒賭熱線：1834 633。
