from typing import Any, Type
from langchain_core.tools import BaseTool, tool
from abc import ABC, abstractmethod
import asyncio
from pydantic import BaseModel, Field
from ..permission import RiskLevel, ToolPolicy, attach_tool_policy


def clawguard_tool(
    func=None,
    *,
    risk: RiskLevel = RiskLevel.SAFE,
    requires_approval: bool = False,
    dry_run_supported: bool = False,
    rate_limit_per_min: int = 0,
    deny_in_autonomous: bool = False,
):
    """
    ClawGuard-aware wrapper around LangChain's @tool decorator.

    It keeps normal LangChain tool behavior, while attaching policy metadata
    for audit, approval gates, and future HITL enforcement.
    """

    def decorator(inner_func):
        wrapped_tool = tool(inner_func)
        policy = ToolPolicy(
            risk=risk,
            requires_approval=requires_approval,
            dry_run_supported=dry_run_supported,
            rate_limit_per_min=rate_limit_per_min,
            deny_in_autonomous=deny_in_autonomous,
        )
        return attach_tool_policy(wrapped_tool, policy)

    if func is None:
        return decorator
    return decorator(func)

# 类模式工具（适合复杂场景）
clawguard_tool = clawguard_tool


class ClawGuardBaseTool(BaseTool, ABC):
    """
    ClawGuard 的标准工具基类。
    如果你的工具需要复杂的初始化逻辑（比如维持一个数据库长连接），
    或者需要保存内部状态，请继承此类并实现 `_run` 方法。
    """
    
    # 未来在扩展层（Extended）做权限控制时，可以用到这个字段
    # required_permission_level: int = 0 
    
    # 也可以加上工具运行超时限制等统一配置
    # timeout_seconds: int = 30 
    name: str
    description: str
    args_schema: Type[BaseModel]
    
    @abstractmethod
    def _run(self, **kwargs: Any) -> Any:
        """
        工具的同步执行逻辑，子类必须实现。
        """
        raise NotImplementedError("子类必须实现 _run 方法")

    async def _arun(self, **kwargs: Any) -> Any:
        """
        工具的异步执行逻辑（可选）。如果你的工具涉及网络请求，强烈建议实现。
        """
        # 默认回退到同步执行
        return await asyncio.to_thread(self._run, **kwargs)


# Backward-compatible class alias for older third-party skills.
ClawGuardBaseTool = ClawGuardBaseTool

# =========================用法============================    
# class AddArgs(BaseModel):
#     a: int = Field(description="第一个加数")
#     b: int = Field(description="第二个加数")


# class AddTool(ClawGuardBaseTool):
#     name: str = "add"
#     description: str = "计算两个数的和"
#     args_schema: Type[BaseModel] = AddArgs

#     def _run(self, a: int, b: int) -> int:
#         return a + b


# if __name__ == "__main__":
#     tool_instance = AddTool()

#     # 直接调用工具
#     result = tool_instance.invoke({"a": 2, "b": 3})
#     print("invoke result:", result)

#     # 异步调用工具
#     async def main():
#         result_async = await tool_instance.ainvoke({"a": 10, "b": 20})
#         print("ainvoke result:", result_async)

#     asyncio.run(main())
