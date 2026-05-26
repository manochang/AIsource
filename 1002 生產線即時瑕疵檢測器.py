import vertexai
from vertexai.generative_models import GenerativeModel, Part
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 定義極度嚴格的 JSON Schema (確保輸出能與工廠機台連動)
qc_inspection_schema = {
    "type": "OBJECT",
    "properties": {
        "is_pass": {
            "type": "BOOLEAN", 
            "description": "是否通過品檢？True 為良品，False 為瑕疵品"
        },
        "defect_type": {
            "type": "STRING", 
            "description": "若為瑕疵品，請指明瑕疵類型 (如：刮痕、缺角、生鏽)。若為良品則填寫 null。"
        },
        "confidence_score": {
            "type": "INTEGER",
            "description": "AI 判斷的信心水準 (0-100)，供後續人工複查參考"
        },
        "reasoning": {
            "type": "STRING",
            "description": "詳細說明判斷理由，例如：'在零件左上角發現長度約 2cm 的刮痕'"
        }
    },
    "required": ["is_pass", "confidence_score", "reasoning"]
}

# 3. 載入模型並套用 JSON 設定 (品檢需要高精度，溫度設為 0)
model = GenerativeModel("gemini-1.5-pro")
generation_config = {
    "response_mime_type": "application/json",
    "response_schema": qc_inspection_schema,
    "temperature": 0.0 # 確保每次檢驗的標準絕對一致
}

def perform_visual_qc(target_image_uri: str, reference_images: list):
    """
    將即時影像與標準品影像進行比對，輸出 JSON 品檢結果
    """
    print(f"👁️ AI 品檢系統正在掃描影像：{target_image_uri}...")
    
    # 準備 Prompt 內容陣列
    prompt_contents = [
        "你是一位擁有 20 年經驗的精密金屬零件品檢專家。你的任務是判斷線上生產的零件是否合格。",
        "請參考以下【標準品與已知瑕疵範例】：\n"
    ]
    
    # 載入參考影像 (Few-Shot Prompting 技巧)
    for ref in reference_images:
        prompt_contents.append(f"範例 ({ref['type']}): {ref['desc']}")
        prompt_contents.append(Part.from_uri(mime_type="image/jpeg", uri=ref['uri']))
    
    # 載入待測影像
    prompt_contents.append("\n請嚴格檢視以下【線上待測影像】，並與上述範例進行比對：")
    prompt_contents.append(Part.from_uri(mime_type="image/jpeg", uri=target_image_uri))
    
    # 執行推理
    response = model.generate_content(
        prompt_contents,
        generation_config=generation_config
    )
    
    return json.loads(response.text)

# ==========================================
# 模擬執行：金屬齒輪的線上品檢
# ==========================================

# 1. 準備參考圖庫 (儲存於 GCS)
references = [
    {"type": "良品 (Pass)", "desc": "表面光滑，無生鏽或刮痕。", "uri": "gs://your-bucket/qc/gear-good-01.jpg"},
    {"type": "不良品 (Defect)", "desc": "邊緣有明顯的缺角 (Chipping)。", "uri": "gs://your-bucket/qc/gear-bad-chipping.jpg"},
    {"type": "不良品 (Defect)", "desc": "表面有明顯的生鏽斑點 (Rust)。", "uri": "gs://your-bucket/qc/gear-bad-rust.jpg"}
]

# 2. 產線攝影機即時拍下的待測影像
target_img = "gs://your-bucket/qc/gear-current-test-item.jpg"

# 執行品檢
qc_result = perform_visual_qc(target_img, references)

# 驗證並印出結果 (模擬工廠戰情室儀表板)
print("\n🏭 [AI 即時品檢報告]")
print(f"✅ 判定結果：{'通過 (PASS)' if qc_result['is_pass'] else '不合格 (REJECT)'}")
if not qc_result['is_pass']:
    print(f"⚠️ 瑕疵類型：{qc_result.get('defect_type', '未知')}")
print(f"🎯 信心水準：{qc_result['confidence_score']}%")
print(f"📝 判斷理由：{qc_result['reasoning']}")

# 系統後續動作 (例如：連動機台剔除不良品)
# if not qc_result['is_pass']:
#     trigger_plc_ejector()