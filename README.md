# FSB001 — 封神榜 伏魔三太子（FC／紅白機）

任天堂紅白機（NES）上的**俯視角單螢幕角色扮演（DQ 式指令戰鬥）**，重現 1995 年 C&E 紅白機作品《封神榜 伏魔三太子》的**哪吒除妖**冒險。**NROM / iNES Mapper 0**：32KB PRG + 8KB **CHR-RAM**，無 mapper 晶片、無擴充音源、無卡帶 RAM。

> 這是對原作的**非商業致敬（homage）**，不是逐位元移植。原卡帶是 **mapper 246**、512KB PRG + 512KB CHR（共 32768 個 8×8 圖塊、去重後 25491 個相異圖塊），數學上塞不進 NROM；因此本作以相同的題材與玩法，用原創程式、原創地圖與程序化產生的圖像重製。**關鍵技術**：CHR 改為 RAM，並在執行期把單色漢字字模從 PRG **串流**進 CHR-RAM 的字型視窗，突破 NROM 256 圖塊的限制（常駐 UI 字＋每行最多 25 個串流字）。原作 ROM 僅在開發時用來研究，未隨專案散布。

## 這是什麼
- **引擎**：單螢幕、非捲動的地圖世界（俯瞰視角），四方向走動、逐格碰撞，NMI 內以 nametable／attribute 影子緩衝上傳畫面。地圖以 **RLE** 壓縮存於 PRG，載入時展開。
- **世界（11 個區域，直線推進）**：陳塘關 → 陳塘關郊 → 東海之濱 → 九灣河 → 東海龍宮（魔王敖丙）→ 翠屏山 → 石磯洞（魔王石磯）→ 乾元山 → 金光洞（太乙真人）→ 朝歌城外 → 朝歌城（最終魔王紂王）。
- **戰鬥**：DQ 式**指令式**戰鬥。主角哪吒可升到 **Lv6**（HP 30→100、攻 9→26、防 4→14）。10 種敵人（蝦兵、蟹將、夜叉、龜丞相、龍兵、石怪、狐妖，以及魔王敖丙／石磯／紂王）。指令為 **攻擊／法術（乾坤圈，耗 4 MP）／仙丹（補 20 HP）／逃走**；擊敗敵人升級。
- **CPU 自動遊玩**：按 **SELECT** 即可交給電腦。CPU 會走完 11 區、自動對話、觸發並打完戰鬥、換區前進，最後**打倒紂王並顯示「過關」**。

> 誠實說明：這是**單線**冒險，把原作的多關情節大幅壓縮為 11 個相連場景，並改編部分順序（例如東海龍宮、石磯洞、乾元山金光洞的拆解）；世界為**單向線性推進**（無回程門），且**魔王房的出口在你打敗該房魔王前不會開啟**（防止繞王）。戰鬥是選單式；沒有存檔、商店、複雜道具欄與隊伍系統。原作的大量圖塊（去重後 25491 個相異圖塊）與原文不可能全部放入 NROM，因此圖形為單色重繪、文字為原創改寫。目標是「一個能在 NROM 上完整玩通、而且畫面能看」的致敬版本。

## 線上試玩
- 試玩頁：<https://yl01inve.github.io/fsb001/demo/>
- 專案首頁（自動導向試玩頁）：<https://yl01inve.github.io/fsb001/>
- 本機：`python3 -m http.server -d docs/demo 8000` 後開 <http://localhost:8000/>

## 畫面
| 標題 | 陳塘關 | 陳塘關郊 | 東海之濱 |
|---|---|---|---|
| ![標題](docs/title.png) | ![陳塘關](docs/town.png) | ![陳塘關郊](docs/field.png) | ![東海](docs/coast.png) |

| 九灣河 | 東海龍宮 | 翠屏山 | 石磯洞 |
|---|---|---|---|
| ![九灣河](docs/river.png) | ![龍宮](docs/palace.png) | ![翠屏山](docs/mountain.png) | ![石磯洞](docs/cave.png) |

| 乾元山 | 金光洞 | 朝歌城 | 過關 |
|---|---|---|---|
| ![乾元山](docs/mountain2.png) | ![金光洞](docs/cave2.png) | ![朝歌城](docs/city.png) | ![過關](docs/clear.png) |

| 對話 | 戰鬥 | 魔王敖丙 | 選單 |
|---|---|---|---|
| ![對話](docs/dialog.png) | ![戰鬥](docs/battle.png) | ![敖丙](docs/boss7.png) | ![選單](docs/menu.png) |

## 操作
| 操作 | 按鍵 |
|---|---|
| 走動 | **↑ ↓ ← →**（十字鍵）／ W A S D |
| 交談・調查・確定 | **A**（J／Space） |
| 取消／關閉選單 | **B**（K） |
| 開啟指令選單 | **START**（Enter） |
| 切換 CPU 自動遊玩 | **SELECT**（Shift） |

## CPU 自動遊玩（可驗證的「過關」）
網頁載入後會自動開始並開啟 CPU 自動遊玩；也可隨時按 **SELECT**／「自動遊玩（CPU）」按鈕切換。CPU 依 `tools/art.py` 產生的航點路線逐區行走、遇 NPC 自動對話、對戰鬥自動選指令（優先乾坤圈、視情況補仙丹），最終**打倒紂王顯示「過關」**。`tools/test.js` 會在無頭模擬器中斷言這條路線確實能走完 11 區並破關。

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
