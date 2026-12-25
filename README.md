# FSB001 — 封神榜 伏魔三太子（FC／紅白機）

任天堂紅白機（NES）上的**俯視角單螢幕角色扮演（DQ 式指令戰鬥）**，重現 1995 年 C&E 紅白機作品《封神榜 伏魔三太子》的**第一關「哪吒除妖」**。**NROM / iNES Mapper 0**：32KB PRG + 8KB CHR-ROM，無 mapper 晶片、無擴充音源、無卡帶 RAM。

> 這是對原作的**非商業致敬（homage）**，不是逐位元移植。原卡帶是 **mapper 246**、512KB PRG + 512KB CHR，塞不進 NROM；因此本作以相同的題材與玩法，用原創程式、原創地圖與程序化產生的圖像，重做成一關可完整遊玩的 NROM 小品。原作 ROM 僅在開發時用來研究，未隨專案散布。

## 這是什麼
- **引擎**：單螢幕、非捲動的地圖世界（俯瞰視角），四方向走動、逐格碰撞，NMI 內以 nametable／attribute 影子緩衝一次上傳畫面。
- **劇情**（封神演義）：哪吒在**陳塘關**向**太乙真人**問路、請他開啟被關上的南門 → 前往**東海之濱**，一路斬殺**蝦兵、蟹將、夜叉** → 闖入**東海龍宮**，打敗龍太子**敖丙**，即**過關**。
- **戰鬥**：DQ 式**指令式**戰鬥。主角哪吒 Lv1：HP 30、MP 12、攻 9、防 4；妖兵有蝦兵（HP 10）、蟹將（HP 14）、夜叉（HP 22），魔王敖丙（HP 50、攻 12、防 5）。指令為 **攻擊／法術（乾坤圈，耗 4 MP）／仙丹（補 20 HP，初始 2 顆）／逃走**。擊敗妖兵可升級（經驗 16 → Lv2、40 → Lv3）。
- **CPU 自動遊玩**：按 **SELECT** 即可交給電腦。CPU 會自己走位、找 NPC 對話、請太乙真人開南門、逐一觸發並打完戰鬥、換區前進，最後**打倒敖丙並顯示「過關」**。

> 誠實說明：這是**單關**小品。原作的多關冒險大幅簡化為一關三段場景；戰鬥是選單式而非原作可能的其他形式；沒有存檔、沒有複雜道具欄與城鎮商店。目標是「一個能在 NROM 上完整玩通、而且畫面能看」的致敬版本。

## 線上試玩
- 試玩頁：<https://yl01inve.github.io/fsb001/demo/>
- 專案首頁（自動導向試玩頁）：<https://yl01inve.github.io/fsb001/>
- 本機：`python3 -m http.server -d docs/demo 8000` 後開 <http://localhost:8000/>

## 畫面
| 標題 | 陳塘關 | 東海之濱 |
|---|---|---|
| ![標題](docs/title.png) | ![陳塘關](docs/town.png) | ![東海](docs/coast.png) |

| 對話 | 戰鬥 | 龍宮 |
|---|---|---|
| ![對話](docs/dialog.png) | ![戰鬥](docs/battle.png) | ![龍宮](docs/palace.png) |

| 魔王敖丙 | 過關 | 選單 |
|---|---|---|
| ![敖丙](docs/boss.png) | ![過關](docs/clear.png) | ![選單](docs/menu.png) |

## 操作
| 操作 | 按鍵 |
|---|---|
| 走動 | **↑ ↓ ← →**（十字鍵）／ W A S D |
| 交談・調查・確定 | **A**（J／Space） |
| 取消／關閉選單 | **B**（K） |
| 開啟指令選單 | **START**（Enter） |
| 切換 CPU 自動遊玩 | **SELECT**（Shift） |

## CPU 自動遊玩（可驗證的「過關」）
網頁載入後會自動開始並開啟 CPU 自動遊玩；也可隨時按 **SELECT**／「自動遊玩（CPU）」按鈕切換。CPU 依 `tools/art.py` 產生的航點路線行走、遇 NPC 自動對話、對戰鬥自動選指令（優先乾坤圈、視情況補仙丹），最終**打倒敖丙顯示「過關」**。`tools/test.js` 會在無頭模擬器中斷言這條路線確實能破關。

## 建置（開發者）
```
make            # 產生 CHR/資料表 -> 組譯連結 -> fsb001.nes -> docs/demo/
make test       # node tools/test.js（通不過會回傳非零）
node tools/shots.js   # 產生 art/shot_*.ppm 截圖
```
需求：`cc65`（`ca65`/`ld65`）、Node.js（`jsnes`，見 `package.json`）、Python 3 + Pillow，以及 **文泉驛正黑**（`/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc`）用於離線點陣化漢字。所有圖像與地圖皆由 `tools/art.py` 程序化產生。

## 專案結構
```
src/main.s      遊戲引擎（狀態機、地圖、碰撞、對話、選單、戰鬥、CPU、畫面）
src/nes.cfg     ld65 記憶體／segment 設定
tools/art.py    產生 CHR-ROM 與所有資料表（地圖、漢字、NPC、敵人、CPU 路線）
tools/emu.js    jsnes 無頭測試骨架（執行、按鍵、讀 RAM、截圖）
tools/test.js   自動化測試（iNES 標頭、走動、碰撞、對話、戰鬥、CPU 破關）
tools/shots.js  各狀態截圖
docs/demo/      jsnes 網頁模擬器（index.html + jsnes.min.js + fsb001.nes）
meetings/       deepseek + glm + muse 三方協作會議紀錄（提示、規格鎖定、審核）
```

## 授權
GPL-3.0（須保留署名）。見 [LICENSE](LICENSE) 與 [NOTICE](NOTICE)。模擬器核心 [jsnes](docs/demo/jsnes-LICENSE.txt) 為 Apache-2.0。本專案由 **deepseek + glm + muse** 三個多模態 AI 代理協作完成。
