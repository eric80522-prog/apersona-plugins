# Apersona 連線方式

**2026-12-22 起，APersona 只提供遠端 MCP 連線。** Claude Code、Codex、Gemini CLI、Antigravity 和 Grok Build 的外掛、附帶的 Skill 及自動提醒已退役。本庫不再發布安裝包。

## 從舊外掛移轉

1. 在原本的 AI 設定中檢查是否已有獨立的 Apersona 連線。若有，沿用該連線，避免新增第二份。
2. 透過宿主的外掛管理器停用舊的 Apersona 套件，關閉舊對話後重新開啟。若還沒連線，在宿主的遠端 MCP 設定填入 `https://www.apersonaai.com/mcp`，選擇 Streamable HTTP 和 OAuth。詳見[各宿主設定](connector/README.md)。
3. 依瀏覽器提示核對工作區、人格及可用權限。回到原對話請 AI 用 Apersona「只查目前工作區與可用人格」，確認正確後再繼續。若已授權但看不到工具，先重新載入連線。
4. 移除舊套件與僅供它使用的市集來源。停發無法清除其他電腦的快取。要撤銷舊授權時，請先在網站辨認要保留的有效連線。

不再使用本機送檔指令。如要加入資料，請在[網站](https://www.apersonaai.com/app)選擇檔案，核對估價後再決定是否讀取。請勿把授權碼、密碼或金鑰貼進對話。
