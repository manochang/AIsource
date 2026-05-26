import sys
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# ==========================================
# 概念展示：Agent 的 Perceive -> Decide -> Act 迴圈
# ==========================================

def run_agent_loop(initial_event, available_tools):
    """
    這是一個展示 Agent 底層運作邏輯的虛擬碼 (Pseudo-code)。
    （已加入 Mock 物件以供執行展示）
    """
    
    # --- Mock 物件設定 (為了讓虛擬碼可執行) ---
    class MockDecision:
        def __init__(self, is_final_answer=False, wants_to_call_tool=False, text="", tool_name="", tool_arguments=""):
            self.is_final_answer = is_final_answer
            self.wants_to_call_tool = wants_to_call_tool
            self.text = text
            self.tool_name = tool_name
            self.tool_arguments = tool_arguments

    class MockGeminiModel:
        def __init__(self):
            self.turn = 0
            
        def predict(self, context, tools):
            self.turn += 1
            if self.turn == 1:
                return MockDecision(wants_to_call_tool=True, tool_name="啟動灑水設備", tool_arguments="{'location': 'B 區'}")
            else:
                return MockDecision(is_final_answer=True, text="已啟動灑水設備，現場粉塵濃度正在下降。")

    gemini_model = MockGeminiModel()

    def execute_python_function(tool_name, tool_args):
        return f"工具 {tool_name} 呼叫成功，參數：{tool_args}"
    # ----------------------------------------
    # 1. 初始感知 (Perceive)
    current_context = [f"系統事件：{initial_event}"]
    
    # 設定最大思考次數，防止 AI 陷入無限迴圈
    max_iterations = 5 
    
    for i in range(max_iterations):
        print(f"\n--- [Agent 迴圈回合 {i+1}] ---")
        
        # 2. 決策 (Decide)：把當前狀況交給大腦 (Gemini) 推理
        print("🧠 [思考中] Gemini 正在分析局勢並決定下一步...")
        decision = gemini_model.predict(current_context, tools=available_tools)
        
        # 情況 A：大腦認為任務已經完成，產出最終人類語言回覆
        if decision.is_final_answer:
            print(f"🎯 [任務完成] Agent 回報：{decision.text}")
            return decision.text
            
        # 情況 B：大腦認為需要採取行動 (呼叫工具)
        elif decision.wants_to_call_tool:
            tool_name = decision.tool_name
            tool_args = decision.tool_arguments
            print(f"🎬 [行動中] Agent 決定使用工具：{tool_name}({tool_args})")
            
            # 3. 行動 (Act)：系統實際執行該工具
            execution_result = execute_python_function(tool_name, tool_args)
            print(f"📡 [獲取回饋] 系統回傳結果：{execution_result}")
            
            # 將執行結果加回 Context 中，作為下一輪的「感知」
            current_context.append(f"執行 {tool_name} 的結果是：{execution_result}")
            
    print("❌ [任務失敗] 超過最大思考次數，Agent 無法解決問題。")
    return "系統需要人類介入處理。"

# 觸發 Agent
# 假設收到 AIoT 感測器傳來的異常訊號
run_agent_loop(
    initial_event="工地 B 區的粉塵感測器數值連續 10 分鐘超過危險閾值", 
    available_tools=["查閱灑水系統狀態", "啟動灑水設備", "發送工安警報"]
)