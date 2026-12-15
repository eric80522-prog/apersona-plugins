# 安全說明與回報

本資料夾是 Apersona 外掛的全部內容（hook、指令、腳本），只用系統的 python3（3.9 以上）標準函式庫，不裝任何套件。這份說明寫外掛做什麼、不做什麼，以及發現問題怎麼回報。

## 外掛會送出什麼

工具參數可能包含提問、原句、結果與經本人核准的建議。一般 MCP 呼叫沒有本機遮罩。只把任務需要且有權使用的內容交給工具。撤銷連線可阻止後續存取，無法回收外部 AI 已經取得的副本。

- 只送去 `https://www.apersonaai.com`（或你在設定裡自己填的網站）。網址必須是 `https://`，只有 `localhost`、`127.0.0.1` 可以用 `http://`。
- 開新對話（Claude Code 預設、Codex 另裝 hook 後）：只向網站拿開場包，帶這段對話的識別與專案位置的雜湊（不是路徑），不送你的字；Antigravity 外掛只有本機文字提醒，不主動連網。
- Codex CLI 可選的每輪提示 hook：只有你主動執行 `apersona_codex.py install` 並在 Codex `/hooks` 核准後才會啟用 `UserPromptSubmit`；啟用後每輪會將你當輪輸入的字先在本機遮掉秘密，連同對話識別送到 `POST /api/memory/turn` 取每輪提示與作廢通知。隨時可用 `apersona_codex.py off`（整台或單一專案）或 `uninstall` 停用。
- 查回想（recall）之後：只送那次回覆的收件識別，不送原文（見下方「MCP 轉送與收件確認」）。
- 送資料夾或 AI 對話紀錄：只有 `/apersona:read` 並一句話說好（同意送出、同意讀取各一次）才送；第一步只在本機列清單，不問網站，一份檔都不送。送出的檔除了秘密先遮，其餘照原樣（人名、電話、Email 不換）；網站把每份讀進來的檔整份文字（秘密已遮）存著、只存不讀，讀的是切好的段，聊天裡你每則訊息前後別人的話（前面最多 3 則、後面 1 則，每則最多 300 字，連同說話者名字）一起上傳當背景。

逐項細節見 README「會送出什麼」。

## 本機先做的保護

- **遮秘密**：手動送檔和選裝的逐輪提示會先在本機遮掉金鑰、通行證、連線字串這類秘密（AWS、GitHub、Slack、Stripe、Google、JWT、私鑰區塊等常見格式，以及 JSON 裡鍵名像 password、secret、token、api key、credential、private key、auth 的值）。遮不全是可能的：沒有固定格式的秘密沒有任何規則辨得出來，請別把它打進對話。
- **排除**：`.git`、`node_modules`、`.env*` 與捷徑（symlink）一律不送；照 `.gitignore`、`.apersonaignore` 挑檔。
- **hook 回來的字是資料**：hook 去掉控制字元，包在固定的兩行標示之間才交給你的 agent；開場最多 8,000 字。
- **不跟重導向**：網站回 3xx 一律視為失敗，不會帶著登入憑證去別的地方。
- **記錄不含內容**：hook 的記錄只有開始、結束、結果與錯誤種類。

## MCP 轉送與收件確認

Claude Code 外掛的 stdio 轉送與 hook 使用同一裝置憑證，不把其他 OAuth 授權換成這台裝置。MCP JSON-RPC 原樣傳送到指定網站，工具參數由呼叫者提供，不套用 hook 的文字截斷或遮罩；請勿把秘密放進工具參數。stdout 只輸出 JSON-RPC，診斷不帶內容或憑證。通知不產生回覆；401、逾時、取消、斷線不會重送工具呼叫，遠端可能已執行，須先查結果再決定是否重做。結束本機轉送不保證取消遠端工作。

PostToolUse 僅確認完整成功 recall 回覆的收件識別，按該回覆對話識別送出，不送原文。伺服器仍核對人格、裝置憑證與對話；沒有結果、失敗、截斷或未知格式不確認。未驗證其他客戶端的回覆事件，不宣稱它們會自動確認。遠端網頁 MCP OAuth 保留原來的獨立授權。

## 登入與憑證

- 登入只有一種：`/apersona:login`（OAuth 裝置碼登入）。沒有金鑰，沒有明文密碼。
- 憑證存在 `~/.apersona/plugin-credentials.json`；資料夾權限 700、檔案 600（Windows 沿用資料夾既有權限）。`~/.apersona/` 下的工作資料夾也是 700。
- hook 與 MCP 轉送工作執行緒自己不換通行證（避免被中途砍掉而整台登出），快到期時另開背景程序換。
- `/apersona:logout` 向網站撤銷這台並刪掉憑證檔；網站上按「登出這台」同樣會讓這台失效。

## 通報安全問題

請用 GitHub 的私下通報：到本外掛所在的公開庫（`eric80522-prog/apersona-plugins`）的 Security 分頁，按「Report a vulnerability」。請不要在公開的 issue 貼漏洞細節、憑證或你的資料。

請附上：外掛版本（`.claude-plugin/plugin.json` 的 `version`）、作業系統、重現步驟與你認為的影響。我們會先確認收到，修好並釋出新版後再公開說明。

## 支援的版本

只支援最新版；舊版請用 `claude plugin update apersona` 更新。
