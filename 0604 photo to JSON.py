import vertexai
from vertexai.generative_models import GenerativeModel, Part
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 定義嚴格的 JSON Schema (這是確保系統不崩潰的關鍵)
# 透過 Schema，我們強迫 AI 只能填寫這些欄位，且必須符合對應的資料型態
invoice_schema = {
    "type": "OBJECT",
    "properties": {
        "is_valid_invoice": {
            "type": "BOOLEAN", 
            "description": "這張圖片是否為有效的發票或收據？"
        },
        "invoice_number": {"type": "STRING", "description": "發票號碼"},
        "date": {"type": "STRING", "description": "開立日期 (YYYY-MM-DD)"},
        "vendor_name": {"type": "STRING", "description": "供應商名稱"},
        "total_amount": {"type": "NUMBER", "description": "含稅總額 (純數字)"},
        "currency": {"type": "STRING", "description": "幣別代碼，例如 TWD, USD"},
        "items": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "description": {"type": "STRING", "description": "品項名稱"},
                    "quantity": {"type": "NUMBER", "description": "數量"},
                    "unit_price": {"type": "NUMBER", "description": "單價"}
                }
            }
        }
    },
    "required": ["is_valid_invoice", "total_amount", "vendor_name"]
}

# 3. 載入模型並套用 JSON 設定
model = GenerativeModel("gemini-1.5-pro")
generation_config = {
    "response_mime_type": "application/json",
    "response_schema": invoice_schema,
    "temperature": 0.0 # 設為 0，確保數字萃取不帶有任何「創意」
}

def process_invoice(image_uri: str):
    """處理發票圖片並回傳 JSON"""
    print("📸 正在讀取與分析單據...")
    
    # 載入圖片 (支援 GCS 路徑或本地檔案)
    image_part = Part.from_uri(uri=image_uri, mime_type="image/jpeg")
    
    # 傳送 Prompt 與圖片給 Gemini
    prompt = "請以專業會計的角度，仔細讀取這張單據的所有細節，並將資料填入指定的 JSON 格式中。"
    
    response = model.generate_content(
        [prompt, image_part],
        generation_config=generation_config
    )
    
    return json.loads(response.text)

# 執行測試
# 假設我們在 Cloud Storage 有一張供應商的請款單照片
result = process_invoice("gs://deli-manufacturing/invoices/sample_001.jpg")

# 驗證並印出結果
if result.get("is_valid_invoice"):
    print(f"✅ 辨識成功！準備寫入 ERP...")
    print(f"供應商：{result['vendor_name']}")
    print(f"總金額：{result['currency']} {result['total_amount']}")
    print(json.dumps(result, indent=2, ensure_ascii=False))
else:
    print("❌ 警告：這似乎不是一張有效的單據照片，請重新上傳。")