import vertexai
from vertexai.generative_models import GenerativeModel
import json

# 1. 初始化環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 定義輸出 Schema，確保 AI 同時輸出「思考過程」與「結果」
salary_audit_schema = {
    "type": "OBJECT",
    "properties": {
        "thought_process": {
            "type": "ARRAY", 
            "items": {"type": "STRING"},
            "description": "列出計算的每一個邏輯步驟"
        },
        "base_bonus": {"type": "NUMBER", "description": "基礎獎金"},
        "tier_bonus": {"type": "NUMBER", "description": "階梯加成獎金"},
        "tax_deduction": {"type": "NUMBER", "description": "預扣稅額"},
        "final_amount": {"type": "NUMBER", "description": "最終實領總額"}
    },
    "required": ["thought_process", "base_bonus", "tier_bonus", "tax_deduction", "final_amount"]
}

# 3. 載入模型並設定 COT 引導
model = GenerativeModel("gemini-1.5-pro")

def calculate_complex_bonus(employee_data: str):
    """
    使用 COT 技巧引導 AI 進行階梯式財務計算
    """
    print("🧮 AI 財務專員正在進行多階梯運算與邏輯審核...")
    
    system_instruction = """
    你是一位極度嚴謹的企業財務審計師。
    在進行任何獎金計算時，你必須遵循 COT (思維鏈) 原則：
    1. 首先，識別所有的輸入變數。
    2. 第二，根據企業規則拆解計算步驟（基礎、階梯加成、扣除額）。
    3. 第三，進行分步加總與稅務計算。
    4. 最後，核對最終金額是否邏輯自洽。
    所有步驟必須清晰記錄在 thought_process 中。
    """
    
    prompt = f"""
    【企業獎金規則】
    - 基礎獎金：達標率 100% 時為 50,000 元。
    - 階梯加成：達標率 100-110% 部分，每 1% 加發 1,000 元；超過 110% 部分，每 1% 加發 2,000 元。
    - 代扣所得稅：總獎金超過 60,000 元時，針對全額預扣 5% 稅金。
    
    【待試算員工資料】
    {employee_data}
    """
    
    response = model.generate_content(
        [system_instruction, prompt],
        generation_config={
            "response_mime_type": "application/json", 
            "response_schema": salary_audit_schema,
            "temperature": 0.0 # 財務計算必須絕對穩定
        }
    )
    
    return json.loads(response.text)

# ==========================================
# 模擬執行：計算一位超業級員工的獎金
# ==========================================
emp_info = "姓名：林大為，本月績效達標率：115%"

audit_report = calculate_complex_bonus(emp_info)

print("\n📑 [AI 財務審計報告 - COT 實踐]")
print("-" * 50)
for i, step in enumerate(audit_report["thought_process"]):
    print(f"步驟 {i+1}: {step}")
print("-" * 50)
print(f"💰 基礎獎金：{audit_report['base_bonus']} 元")
print(f"🚀 階梯加成：{audit_report['tier_bonus']} 元")
print(f"🧾 預扣稅額：{audit_report['tax_deduction']} 元")
print(f"💵 實領總額：{audit_report['final_amount']} 元")