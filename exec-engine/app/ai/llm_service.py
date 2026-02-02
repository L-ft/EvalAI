import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")

async def generate_test_scenarios(api_doc):
    prompt = f"""
    你是一个顶尖自动化测试专家。请根据以下接口文档生成 3 个关键测试场景：
    文档: {api_doc}
    要求：包含正向路径、边界值、异常流。
    格式：JSON 列表。
    """
    # 实际调用 (此处模拟)
    return [
        "Scenario 1: Valid credentials login",
        "Scenario 2: Invalid password attempt",
        "Scenario 3: Empty fields validation"
    ]

async def analyze_failure(error_log):
    prompt = f"分析以下自动化测试失败日志并给出人类可读的改进建议：\n{error_log}"
    # 实际调用 (此处模拟)
    return "错误原因为元素定位超时，建议检查页面加载状态或更新 CSS 选择器。"
