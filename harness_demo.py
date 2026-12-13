
import time

# 模拟工具
attempts = 0

def search(query):
    global attempts
    attempts += 1

    if attempts == 1:
        raise TimeoutError("模拟网络超时")

    return f"检索结果：{query} 支持状态管理和持久化"

# 工具注册中心
TOOLS = {
    "search": search
}

# 模拟 LLM 决策，不需要真实 API
def mock_llm(state):
    if not state["observations"]:
        return {
            "action": "tool",
            "name": "search",
            "args": {"query": state["task"]}
        }

    return {
        "action": "finish",
        "answer": state["observations"][-1]
    }

# 工具调用与异常重试
def execute_tool(name, args, retries=3):
    if name not in TOOLS:
        raise ValueError(f"未注册工具: {name}")

    for i in range(retries):
        try:
            return TOOLS[name](**args)
        except TimeoutError:
            print(f"工具超时，第 {i + 1} 次尝试失败")
            if i == retries - 1:
                raise
            time.sleep(0.5)

# Agent Harness
def run_agent(task, max_steps=5):
    state = {
        "task": task,
        "observations": [],
        "steps": 0,
        "status": "running"
    }

    for step in range(max_steps):
        state["steps"] = step + 1
        decision = mock_llm(state)

        if decision["action"] == "finish":
            state["status"] = "completed"
            state["answer"] = decision["answer"]
            return state

        if decision["action"] == "tool":
            try:
                result = execute_tool(
                    decision["name"],
                    decision["args"]
                )
                state["observations"].append(result)

            except Exception as e:
                state["status"] = "failed"
                state["error"] = str(e)
                return state

        else:
            state["status"] = "failed"
            state["error"] = "未知动作"
            return state

    state["status"] = "max_steps_exceeded"
    return state


if __name__ == "__main__":
    result = run_agent("LangGraph")
    print(result)
    print(111)
