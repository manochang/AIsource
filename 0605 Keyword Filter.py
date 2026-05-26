import re

def is_sql_safe(generated_sql: str) -> bool:
    """檢查 AI 生成的 SQL 是否包含危險指令"""
    
    # 轉換為大寫以方便比對
    sql_upper = generated_sql.upper()
    
    # 定義危險黑名單
    dangerous_keywords = [
        r'\bDROP\b', r'\bDELETE\b', r'\bUPDATE\b', 
        r'\bINSERT\b', r'\bALTER\b', r'\bTRUNCATE\b', 
        r'\bGRANT\b', r'\bREVOKE\b', r'\bEXEC\b'
    ]
    
    # 只要命中任何一個黑名單，就退回
    for keyword in dangerous_keywords:
        if re.search(keyword, sql_upper):
            print(f"⚠️ 警告：偵測到危險指令 [{keyword}]，已攔截！")
            return False
            
    # 必須確保是 SELECT 開頭 (更嚴格的白名單做法)
    if not sql_upper.strip().startswith("SELECT"):
        print("⚠️ 警告：SQL 不是以 SELECT 開頭，已攔截！")
        return False

    return True

# 測試
ai_sql = "DELETE FROM inventory WHERE qty = 0;"
if not is_sql_safe(ai_sql):
    # 拒絕執行，並回傳固定錯誤訊息給使用者
    return "很抱歉，我只能執行資料查詢任務，無法修改或刪除資料。"