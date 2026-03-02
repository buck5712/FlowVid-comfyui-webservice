# 8096 / 8189 上看不到 ComfyUI Manager — 問題分析

## 結論（一句話）

**/opt 用的 `custom_nodes` 是指向「你 home 路徑」的 symlink，在跑 /opt 的那台機子上該路徑不存在或不可見，所以容器裡等於沒有 custom nodes，也就沒有 Manager。**

---

## 1. 你 home 目錄（comfyui-platform）有沒有 Manager？

**有。**  
`/home/buck.hsu@SUNSYS/comfyui-platform/comfyui_dev/ComfyUI/custom_nodes/` 底下有 **ComfyUI-Manager** 以及很多其他 nodes（ComfyUI-WanVideoWrapper、ComfyUI-Impact-Pack 等），所以在家目錄起 dev 時會看到 Manager。

---

## 2. /opt 上為什麼沒有 Manager？

在 **/opt/comfyui/animate_dance** 的結構是：

- `comfyui_dev/ComfyUI/custom_nodes` → symlink 到 `../custom_nodes`（即 `comfyui_dev/custom_nodes`）
- `comfyui_dev/custom_nodes` 本身又是 **symlink**，指向：
  - **`/home/buck.hsu@SUNSYS/comfyui_data/custom_nodes`**

也就是說，在 /opt 那台機子上，容器掛載的是 `/opt/.../comfyui_dev`，讀到的 `custom_nodes` 最後會去解譯 **你 home 的絕對路徑**。  
若：

- /opt 的服務是跑在 **另一台機器**（例如 VL-ta-gpu-2），那台機上沒有 `SUNSYS\buck.hsu` 的 home，或沒有 `comfyui_data`，
- 或即使同一台，但該路徑沒掛載、權限不對，

容器裡就會等於「沒有 custom_nodes」或只有空目錄，**ComfyUI-Manager 自然不會出現**。

所以：**不是「platform 目錄沒有 Manager」，而是「/opt 用的 custom_nodes 根本不是 platform 那套，而是指向一個在跑 /opt 的環境裡無效的路徑」。**

---

## 3. 為什麼 git pull 沒有把 Manager 拉下來？

**custom_nodes 沒有進版控。**  
在 comfyui-platform 裡，`comfyui_dev/ComfyUI/custom_nodes/` 底下的內容沒有被 `git add` 追蹤（可能一開始就沒納入、或體積大、或 .gitignore 有排除），所以：

- 你 push 的只有「有追蹤的檔案」
- 在 /opt 做 `git pull` 只會更新這些檔案，**不會出現 custom_nodes 裡的 ComfyUI-Manager 等**

因此單靠 git 不會補齊 Manager。

---

## 4. 要怎麼讓 /opt 也有 Manager？

可以擇一或搭配：

### 做法 A：把 custom_nodes 實體複製到 /opt（建議先做）

在「有 platform 那份 custom_nodes」的機器上，把 **實體目錄** 同步到 /opt，讓 /opt 不再依賴指向 home 的 symlink：

1. 刪除或改名 /opt 的 symlink，改成「真實目錄」：
   ```bash
   # 在跑 /opt 的那台機子上
   rm /opt/comfyui/animate_dance/comfyui_dev/custom_nodes
   mkdir -p /opt/comfyui/animate_dance/comfyui_dev/custom_nodes
   ```
2. 從 home（或 platform）把整份 custom_nodes 同步過去，例如：
   ```bash
   rsync -av /home/buck.hsu@SUNSYS/comfyui-platform/comfyui_dev/ComfyUI/custom_nodes/ \
     /opt/comfyui/animate_dance/comfyui_dev/custom_nodes/
   ```
   （若 platform 和 /opt 在不同機器，用 ssh：  
   `rsync -av .../custom_nodes/ user@VL-ta-gpu-2:/opt/comfyui/animate_dance/comfyui_dev/custom_nodes/`）

這樣 /opt 的 ComfyUI 就會用「本機實體目錄」的 nodes，**Manager 就會出現**，之後可再用 Manager 在 /opt 上補其他 node。

### 做法 B：把 ComfyUI-Manager 納入 git（中長期）

若希望「clone + pull 後就有 Manager」、不靠 rsync：

- 在 comfyui-platform 裡把 `comfyui_dev/ComfyUI/custom_nodes/ComfyUI-Manager` 加入版控並 push。
- 在 /opt 的 animate_dance（或你實際用的 repo）裡，若結構是「comfyui_dev/custom_nodes 為實體目錄」，則 pull 後就會有 Manager；若目前是 symlink，仍要先改成實體目錄（做法 A 的步驟 1），再從 git 長出內容或再 rsync 一次。

先做 A，再視需要做 B，會最穩。

---

## 5. 小結

| 問題 | 原因 |
|------|------|
| 8096 上看不到 Manager | /opt 的 custom_nodes 是指向 home 的 symlink，在跑 /opt 的環境裡無效，等於沒有 nodes |
| platform 目錄有沒有 Manager？ | 有，在 `comfyui_dev/ComfyUI/custom_nodes/ComfyUI-Manager` |
| 為何 git pull 沒補齊？ | custom_nodes 未納入版控，pull 只會更新已追蹤檔案 |
| 建議 | 用 rsync 把 platform 的 custom_nodes 同步到 /opt 的「實體目錄」，必要時再把 Manager 納入 git |

---

**comfyui_prod 的 .gitignore** 已改成和 comfyui_dev 一致（補上 `!ComfyUI/comfy/ldm/models/` 與 `!ComfyUI/comfy/ldm/models/*.py`），prod 之後若要追蹤同一支 `autoencoder.py` 也可一併 add/commit。

---

## 6. Comfyroll Studio 在 Manager 顯示 Missing 的修復（2025-03）

**原因：** `comfyui_dev` 底下的 **ComfyUI_Comfyroll_CustomNodes** 之前是 **git submodule**（160000）。在 /opt 做 `git pull` 時只會拿到 submodule 的 commit 指標，**不會下載實際檔案**，所以該目錄是空的，ComfyUI Manager 會顯示為 Missing、也無法透過 Manager 安裝。

**已做修復：** 已將 comfyui_dev 的 Comfyroll 從 submodule 改為一般追蹤檔案（與 comfyui_prod 一致），commit：`fix(dev): track Comfyroll Studio as normal files instead of submodule`。

**你在 /opt 要做的事：**

1. 在 **home** 的 comfyui-platform 執行：`git push`（把上述 commit 推到 animate_dance remote）。
2. 在 **/opt/comfyui/animate_dance** 執行：`git pull origin main`（或你使用的 branch）。  
   - 若之前有 symlink 擋住 pull，請先刪除 `comfyui_dev/ComfyUI/custom_nodes` 與 `comfyui_dev/custom_nodes` 的 symlink，再 pull。
3. 重啟 8189 的 dev engine。  
4. 之後 **Comfyroll Studio** 會隨 repo 一起下來，Manager 不應再顯示 Missing；若仍顯示，可試「Update」或重開 ComfyUI。
