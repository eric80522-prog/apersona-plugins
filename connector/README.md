# Apersona 連接器（只有 MCP）

預設直接連遠端 MCP。已有 Apersona 連線或外掛時先驗證原連線，不重複安裝。AI 能按情境查詢，是否每次開場都會呼叫取決於宿主。

網址（固定一個，人格由你登入時授權的那個決定）：

    https://www.apersonaai.com/mcp

認證用 OAuth 2.1，已上線。第一次連時會跳出登入頁，登入後按「允許」即可，不用貼金鑰。

最多六支工具，依你當下的權限顯示。各支的動作用 `mode` 分（`claim` 用 `kind`）：

| 工具 | 做什麼 | 載入 |
|---|---|---|
| `opening` | 對話開場拿生效的規矩、紅線與未結往來 | 一開始就載入 |
| `lookup` | 問現在這個處境他會怎麼選 | 一開始就載入 |
| `recall` | 找原話（`search`、`reply_context`）、查出處與交付全文（`piece`、`history`）、列最近的判讀（`decisions`） | 一開始就載入 |
| `inbox` | 看只有本人答得了的題（`list`），轉述本人的回答（`answer`）、查經授權的獨立決議（`decisions`） | 用到才載入 |
| `claim` | 記本人的規矩、更正、否認、回覆偏好與事後回報（`kind` 分種類） | 用到才載入 |
| `workspace` | 人格與分組、上傳與進度、花費與計分卡 | 用到才載入 |

舊的工具名（例如 `source`、`report_outcome`、`upload_files`）已經併進這六支，再叫會回 `unknown_tool`。

## Claude.ai、ChatGPT、Grok（Grok Bot）與其他遠端 MCP 客戶端

1. 在客戶端新增自訂遠端 MCP，名稱填 `Apersona`，伺服器網址填上面的 `/mcp`。
   - **Grok／Grok Bot（`grok.com`）**：於 `grok.com/connectors`（或團隊管理介面／對話中請 Grok Bot 新增遠端連接器）選擇 **Remote HTTPS / Custom MCP Connector**，填入 `https://www.apersonaai.com/mcp`。
2. 認證選 OAuth。Apersona 支援動態用戶端註冊（DCR），不需要自行貼金鑰；按平台流程登入網站，選人格並由本人允許（純連接器預設查詢與回報，可在授權頁或網站設定開啟上傳與修改）。
3. 在對話中啟用這個連接器，先請 AI 呼叫 `opening`。之後沿用回覆中的 `conversation_id`；沒有 hook 不會自動開場，也不會在每輪自動收錄原話。

實際新增入口與可用範圍依平台版本、工作區權限及安全設定而異。ChatGPT 的官方說明見 [新增自訂 MCP](https://developers.openai.com/api/docs/guides/custom-mcp-server)；建立後仍需安裝並在對話使用，不以建立成功當作首次查詢已完成。

## Anthropic Duet、Meta Muse、Gemini 網頁版、Cursor

這幾個平台的入口名稱不同，填的東西一樣：

| 平台 | 在哪裡加（依平台方案開放） | 填什麼 |
|---|---|---|
| Anthropic Duet | 自訂連接器（Custom Connectors） | 網址填 `https://www.apersonaai.com/mcp`，認證選 OAuth |
| Meta Muse | 自訂連接器（Custom Connectors） | 同上 |
| Gemini 網頁版／App | 自訂應用（Custom Apps） | 同上 |
| Cursor | 設定檔 `~/.cursor/mcp.json`（或專案的 `.cursor/mcp.json`） | `{"mcpServers": {"apersona": {"url": "https://www.apersonaai.com/mcp"}}}` |

- 不用貼金鑰：第一次連時平台會自己註冊（DCR）、跳出 Apersona 登入頁，本人選人格並按「允許」。
- 預設允許查詢，依角色可回報引用原句與事後結果；要讓它上傳或修改，在授權頁勾選，或之後到網站的「已連線」切換。平台只要求唯讀（`owner:read`）時，也只開放查詢與授權範圍內的回報；`offline_access`、`openid` 這類額外範圍不影響權限，續約憑證一律會發。
- 平台只先用 GET 探測、或只找 `/.well-known/openid-configuration` 也可以：沒登入時一律回 401 並指出登入資料在哪，登入頁照樣會跳出來。

這些平台的入口是否對你的帳號開放，依平台方案與工作區設定而定；Apersona 這一側的協定流程（探索、動態註冊、PKCE 授權、續約、初始化與工具呼叫）已在測試環境逐家模擬跑過，但不代表每個平台都已完成實機驗收。

遠端 MCP 與本機外掛的裝置登入是獨立授權。收件確認須由取得 recall 回覆的同一憑證，帶該回覆的 `conversation_id` 與 `received`；不能由另一台裝置代確認。這裡列的是服務已支援的協定流程，不代表每個平台皆完成實機驗收。

## Codex

**桌面版**　在「設定 → MCP 伺服器」檢查 apersona。首次新增選 Streamable HTTP，網址填 `https://www.apersonaai.com/mcp`，儲存後按提示重新啟動。只有出現登入要求時才選 Authenticate。參考 [Codex 官方說明](https://developers.openai.com/codex/mcp/)。

**更新時**　同一環境、連線與權限下，先沿用有效授權。更新外掛無須先解除連線。已撤銷、過期且無法續約或需要不同權限時才由本人決定是否重新授權。

**命令列**　第一次連接才執行以下指令。

    codex mcp add apersona --url https://www.apersonaai.com/mcp

1. 新增時若已開啟登入，直接沿用。已有設定但未登入時才執行 `codex mcp login apersona`。使用 Codex 提供的登入流程，讓本人在瀏覽器確認人格與權限。不要讀取憑證檔或在聊天中貼金鑰。
2. 保留原題。回到同一段對話用 `opening` 核對人格，依原題需要用 `lookup` 判讀或用 `recall` 查原話。網站授權後，Codex 仍可能詢問單次工具許可。
3. 工具就緒後直接接原題。只有對話停在等待授權時才提醒本人繼續。確認工具未載入時才重新載入連線，命令列可用 `codex resume` 選回原對話。勿重裝、另開代理代查或宣稱已取得資料。

**整合 Codex App Server 時**　可先在宿主暫存尚未送出的任務。用同一對話的 `mcpServer/oauth/login`，核對 `mcpServer/oauthLogin/completed` 的伺服器、對話、登入識別與成功狀態，再以 `mcpServerStatus/list` 同時指定 `threadId` 與 `serverName`，確認該對話的工具就緒。只查總清單可能看見其他連線的狀態。若登入由外部命令列完成，原對話的工具仍未載入，宿主可呼叫一次 `config/mcpServer/reload`，等就緒後重查。先核對人格，任務仍有效且尚未送出才送一次。正在回答時交回原輪，不另發新題。取消、逾時或對話不符就停止，重複通知不可重送。這些操作由[宿主程式](https://developers.openai.com/codex/app-server/)執行，網站不能代替它啟動對話。

需要額外設定與排錯指引時，可改用[選配外掛](../README.md#optional)。

## Claude Code

讓助理透過 MCP 取開場包、依需要查記憶：

    claude mcp add --transport http apersona https://www.apersonaai.com/mcp

想在 Claude Code 開新對話時自動取開場包，可安裝 [Claude Code 外掛](../README.md)。使用 Codex CLI 的人可以另外設定[每輪提示](../plugin/README.md)。

<a id="task"></a>
## 給 AI 的任務指南

1. 沿用可用的連線。請本人完成登入，別索取憑證。以當下工具清單為準。用實際回覆核對人格。查無依據與沒有權限要分開說，直接接續原題。
2. 只有本人經驗會改變答案時才查判讀。只送必要情境，找原話用 `recall`。查過去的判讀用 `recall(mode="decisions")`。單純翻譯或算數直接做。本人指定只用 Apersona 時，查不到就說明，不改查郵件、通訊軟體或本機檔案。若需要嚴格限定來源，請在宿主停用其他工具。
3. 查本人逐案分享的決議用 `inbox(mode="decisions", contract=1)`。只能使用本連線仍可見的版本與範圍。換工具、改版或撤權後重查，不能拿舊副本補出缺少的資料。決議不授予執行權。
4. 本人要求且工具支援才用 `submit_decision` 提案。獨立決議寫入帶 `contract=1` 和唯一 `key`，重送同一件沿用。確認或撤回用 `decide` 或 `withdraw_decision`，核對版本、範圍、本人原話與網站該題確認碼。回報結果用 `report_decision`。工具不支援就停在草稿，不改用一般答題或長期規矩。
5. **不要自動送回 AI 建議。** 只有原連線有上傳與修改權限、已登記且尚未回報結果時，才可由本人逐次選送。本人在網站「決策紀錄」展開該輪，貼上要留下的建議與理由，在瀏覽器產生確認碼。本人交付該碼後，原 AI 才可送 `claim(kind="advice", turn_id=…, text=…, confirm_code=…)`。只送核准文字，絕不送整段對話。不同用途的碼不通用。沒有此操作或無法確認時保持未送。
6. 若本人想公開分享，另寫草稿。只用核准公開的材料，分開原本做法、卡點、實際嘗試、結果、限制及重做方式。附一張「情境 → 條件 → 改變 → 行動」圖，標明示範或實測。移除識別碼、私人引句和內部連結，交本人核對，不代發。
