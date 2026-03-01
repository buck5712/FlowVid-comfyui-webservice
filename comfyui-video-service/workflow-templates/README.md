# Workflow Templates

ComfyUI workflow JSON 模板目錄，每個服務功能對應一組 workflow + prompts 檔案。

## 檔案對應關係

| 檔案 | 對應服務 | 說明 |
|------|----------|------|
| `wan-animate.json` | **Animate Dance** (8096) | 主要 workflow，輸入圖片生成動畫影片 |
| `default_prompts.json` | **Animate Dance** (8096) | Animate Dance 預設 prompt 值 |
| `SteadyDancer.json` | **Human Dance** (8096) | 主要 workflow，輸入人物圖片 + 參考舞蹈影片 |
| `wanvideo_2_2_5B_ovi_Raretutor.json` | **Ovi** (8097 legacy) | 舊服務 workflow，保留供 8097 使用 |
| `default_prompts_owi.json` | **Owi** (8097 legacy) | Owi 服務預設 prompt 值 |

## Mapper 對應

每個 workflow 有對應的 Python mapper 負責填入參數：

| Mapper | Workflow |
|--------|----------|
| `backend/services/workflow_mapper_v1.py` | `wan-animate.json` |
| `backend/services/workflow_mapper_steadydancer.py` | `SteadyDancer.json` |
| `backend/services/workflow_mapper_ovi.py` | `wanvideo_2_2_5B_owi_Raretutor.json` |

## 更新 Workflow

1. 在 ComfyUI Web 界面 (http://192.168.7.212:8190) 設計並測試 workflow
2. 點擊 **"Save (API Format)"** 匯出 JSON（非一般 Save）
3. 替換此目錄的對應檔案
4. 更新對應 mapper 的 node ID 映射（如有節點變動）




