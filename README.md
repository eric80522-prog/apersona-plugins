# Apersona · 連接你的 AI

讓 AI 在手上的任務中查到你曾經怎麼決定、當時有哪些條件，以及這次有什麼不同。

**預設直接連遠端 MCP，外掛選配。** 已連過或裝過外掛，先在要使用的 AI 裡問「請用 Apersona 確認目前連到哪個人格」。能回覆正確人格就繼續原題。若要求登入，沿用那筆連線。請勿重複新增同名伺服器。

## 第一次連接

只選適用的一種方式。不用下載本庫或提供金鑰。

- **Codex 桌面版** 優先在設定的 MCP 伺服器連接，詳見[桌面步驟](connector/README.md#codex)。更新外掛時沿用有效授權。
- **Codex CLI** 在終端機執行 `codex mcp add apersona --url https://www.apersonaai.com/mcp`。
- **Claude Code** 在終端機執行 `claude mcp add --transport http apersona https://www.apersonaai.com/mcp`。
- **Gemini CLI** 執行 `gemini mcp add --transport http apersona https://www.apersonaai.com/mcp`，在對話中用 `/mcp auth apersona` 登入。
- **其他 AI** 在支援遠端 MCP 和 OAuth 的設定中新增 Apersona，網址填 `https://www.apersonaai.com/mcp`。詳見[各平台接法](connector/README.md)。若工作區未開放，先用[網站](https://www.apersonaai.com/app)試問。

由本人核對工作區、人格與權限後允許。回到原本的 AI 實際查一次，終端機登入成功仍須在桌面版另驗。需要人協助時說明卡在授權、找不到工具或查無依據，請勿貼上憑證。

## 先拿一件事來試

把下方虛構問題交給你的 AI，看看它能否分清楚上次的決定和這次的條件。

> 客戶想週五上線。上次放行的前提是通過回復演練，這次還沒做。請先擬回信，再說明哪個條件改變時可以改口。不要寄出或記成長期規矩。

一般 AI 也能根據題目回答。接上 Apersona 後，換成你有權查的案件，試著不重貼上次的條件。請 AI 列出查到的依據、這次的差異、還缺什麼和回信草稿。找不到就保留未知。只有授權成功還不夠，先確認工具真的回了資料。

[給 AI 的操作指南與跨工具決議](connector/README.md#task) · [傳送範圍與本機保護](plugin/SECURITY.md)

這個公開庫提供接入程式。判讀由遠端服務處理。工具參數會傳往服務，請勿放入密碼、金鑰或不必要的私人資料。

<a id="optional"></a>
## 選配外掛

直接連線就能查詢人格、判讀和已授權決議。是否自動呼叫由 AI 宿主決定。若需要下列額外功能，再選對應的外掛。內含 MCP 的套件與直接連線擇一，切換前先確認原有授權和設定，不要自行撤銷其他裝置的連線。

### Claude Code：自動取開場包

    claude plugin marketplace add eric80522-prog/apersona-plugins
    claude plugin install apersona@apersona

裝好後打開自動更新（在 Claude Code 打 `/plugin`，到 Marketplaces 分頁選 `apersona`，選 Enable auto-update），不然新版要手動更新，見 [plugin/README.md](plugin/README.md)。

第一行把這個庫登記為外掛來源（`apersona`），不安裝任何東西；第二行安裝其中的 `apersona` 外掛，裝了：

- MCP 伺服器 `apersona`：本機 stdio 轉送到網站，與 hook 共用裝置登入，不另建 OAuth 授權。
- Claude Code 的 hook 在開新對話時拿開場包、在助理呼叫 `recall` 後確認收件。助理需要相關記憶時會呼叫 `recall`。要先在 Claude Code 打一次 `/apersona:login`，到瀏覽器按「允許」；登入存在你這台的 `~/.apersona/plugin-credentials.json`，沒登入時 hook 不擋提問，MCP 會提示先登入。
- `/apersona:login`、`/apersona:logout`、`/apersona:on`、`/apersona:off`、`/apersona:read` 指令（`read` 把你指定資料夾的原始檔送到網站，送前先問你、先在本機遮秘密）。

裝完後打 `/apersona:login` 登入一次（人格由你授權的那個決定，不用填人格識別碼或金鑰）。詳細見 [plugin/README.md](plugin/README.md)。

### Codex 桌面：原生外掛

    codex plugin marketplace add https://github.com/eric80522-prog/apersona-plugins.git
    codex plugin add apersona@apersona

回桌面重新載入外掛，選 Apersona 執行 setup，由本人完成一次 OAuth。接著直接問正在做的事，skill 會取開場、查本人經驗並附來源回答。這個 Codex 包不需要 Python／Bash、不載入 Claude hooks、不另做裝置碼登入。

Codex CLI 的直接連線與外掛均已用合成案例驗證登入、查詢與取證。各桌面版本的重新連線仍需個別確認。詳細見 [接入說明](plugin/README.md)。

### Codex CLI：選配本機 hook

已直接連線且需要開場與每輪提示時，另有隔離安裝腳本與排錯步驟，見 [Codex 接入說明](plugin/README.md)。Codex hook 沒有自動確認 recall 收件的已驗證事件契約；客戶端須沿同一 MCP 憑證回傳 `received`，不能用另一筆裝置登入代確認。

### Antigravity／Gemini CLI／Grok Build

下載本庫後，`plugin/antigravity`、`plugin/gemini` 與 `plugin/grok`（搭配 `.grok-plugin/marketplace.json`）分別是各家的原生安裝根。都用遠端 MCP 與 OAuth，不用 API key；Antigravity 與 Grok Build 另有注入工具呼叫指引的 hook，Gemini 使用 extension skill。安裝命令及限制見 [原生外掛說明](plugin/README.md#grok-build原生外掛)。

    grok plugin marketplace add https://github.com/eric80522-prog/apersona-plugins.git
    grok plugin install apersona@apersona --trust

已驗 Antigravity manifest schema／hook JSON 契約，以及隔離 Gemini CLI 的 extension、skill 與 MCP 設定載入；尚未完成真人 OAuth 與首問。Gemini 安裝結尾曾出現 Windows libuv assertion，後續 list 命令成功，不能據此宣稱所有環境安裝全綠。

### 收件確認與驗證範圍

Claude Code 的 PostToolUse 從成功完整的 recall 結果取出伺服器對話識別與收件識別，使用同裝置確認。丟失、錯誤、截斷與未知格式不確認，其他裝置不能代確認。舊版更新後需重新開啟 Claude Code 載入新的 MCP 掛載。已驗證隔離本機 MCP、憑證隔離與 Python 3.9；真 Claude Code 平台更新、事件與重連尚未實機驗收。

遠端 `/mcp` 的網頁 OAuth 接法維持不變。轉送逾時或取消不會重送工具呼叫，遠端可能已執行，應先查結果。

## 授權

MIT，見 [LICENSE](LICENSE)。
