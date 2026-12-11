# Apersona 連接器（只有 MCP）

連接器就是在 AI 助理裡加一個網址。加好之後，助理可以查你的人格、記憶與預決策；它不會在每次開新對話時自動帶記憶（那是外掛的事，見上一層的說明）。

網址（固定一個，人格由你登入時授權的那個決定）：

    https://www.apersonaai.com/mcp

認證用 OAuth 2.1，已上線。第一次連時會跳出登入頁，登入後按「允許」即可，不用貼金鑰。

連上後只有六支工具，各支的動作用 `mode` 分（`claim` 用 `kind`）：

| 工具 | 做什麼 | 載入 |
|---|---|---|
| `opening` | 對話開場拿生效的規矩、紅線與未結往來 | 一開始就載入 |
| `lookup` | 問現在這個處境他會怎麼選 | 一開始就載入 |
| `recall` | 找原話（`search`、`reply_context`）、查出處與交付全文（`piece`、`history`）、列最近的判讀（`decisions`） | 一開始就載入 |
| `inbox` | 看只有本人答得了的題（`list`），轉述本人的回答（`answer`） | 用到才載入 |
| `claim` | 記本人的規矩、更正、否認、回覆偏好與事後回報（`kind` 分種類） | 用到才載入 |
| `workspace` | 人格與分組、上傳與進度、花費與計分卡 | 用到才載入 |

舊的工具名（例如 `source`、`report_outcome`、`upload_files`）已經併進這六支，再叫會回 `unknown_tool`。

## Claude.ai、ChatGPT、Grok（Grok Bot）與其他遠端 MCP 客戶端

1. 在客戶端新增自訂遠端 MCP，名稱填 `Apersona`，伺服器網址填上面的 `/mcp`。
   - **Grok／Grok Bot（`grok.com`）**：於 `grok.com/connectors`（或團隊管理介面／對話中請 Grok Bot 新增遠端連接器）選擇 **Remote HTTPS / Custom MCP Connector**，填入 `https://www.apersonaai.com/mcp`。
2. 認證選 OAuth。Apersona 支援動態用戶端註冊（DCR），不需要自行貼金鑰；按平台流程登入網站，選人格並由本人允許（純連接器預設為真唯讀，可在授權頁或網站設定開啟上傳與修改）。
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
- 預設只能查不能改；要讓它上傳或修改，在授權頁勾選，或之後到網站的「已連線」切換。平台只要求唯讀（`owner:read`）時，就算勾了也只給唯讀；`offline_access`、`openid` 這類額外範圍不影響權限，續約憑證一律會發。
- 平台只先用 GET 探測、或只找 `/.well-known/openid-configuration` 也可以：沒登入時一律回 401 並指出登入資料在哪，登入頁照樣會跳出來。

這些平台的入口是否對你的帳號開放，依平台方案與工作區設定而定；Apersona 這一側的協定流程（探索、動態註冊、PKCE 授權、續約、初始化與工具呼叫）已在測試環境逐家模擬跑過，但不代表每個平台都已完成實機驗收。

遠端 MCP 與本機外掛的裝置登入是獨立授權。收件確認須由取得 recall 回覆的同一憑證，帶該回覆的 `conversation_id` 與 `received`；不能由另一台裝置代確認。這裡列的是服務已支援的協定流程，不代表每個平台皆完成實機驗收。

## Claude Code

讓助理透過 MCP 取開場包、依需要查記憶：

    claude mcp add --transport http apersona https://www.apersonaai.com/mcp

想在 Claude Code 開新對話時自動取開場包，可安裝 [Claude Code 外掛](../README.md)。使用 Codex CLI 的人可以另外設定[每輪提示](../plugin/README.md)。
