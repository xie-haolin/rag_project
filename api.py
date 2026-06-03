import time
import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from rag import RagService, session_config
#uvicorn api:app --reload
"""
RAG 问答服务 - FastAPI 后端接口

功能：
- 提供 /ask 接口，接收用户问题，返回 RAG 答案
- 支持多轮对话（通过 session_id 区分不同用户）
- 包含请求日志、异常处理、模型单例加载等工程优化
"""
# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
# ==================== 创建 FastAPI 应用 ====================
app = FastAPI(title="RAG 问答服务")

# 启动时加载一次 RAG 服务
# ==================== 模型单例加载（依赖注入思想） ====================
# 关键优化：服务启动时只加载一次 RAG 实例
# 避免每个请求都重新加载模型，减少延迟和内存开销
# 面试时可以讲：使用依赖注入思想，将 RAG 服务作为全局单例
rag_service = RagService()

# 中间件：记录请求耗时
# ==================== 中间件：请求日志与耗时监控 ====================
# 中间件会在每个请求进入和离开时执行
# 记录请求方法、路径、状态码、处理耗时
# 这是工程化的重要体现：可观测性
@app.middleware("http")
async def log_requests(request, call_next):
    """
    记录每个 HTTP 请求的耗时和状态码
    """
    start_time = time.time()                      # 记录开始时间
    response = await call_next(request)           # 执行真正的请求处理
    process_time = time.time() - start_time       # 计算耗时
    # 输出日志格式：GET /ask - 200 - 0.123s
    logger.info(
        f"{request.method} {request.url.path} - "
        f"{response.status_code} - {process_time:.3f}s"
    )
    return response
# ==================== 请求体模型 ====================
# 使用 Pydantic 定义请求格式，FastAPI 会自动校验
class QueryRequest(BaseModel):
    question: str# 用户问题，必填
    session_id: str = "user_001" # 会话ID，用于区分不同用户/对话，默认为 user_001


# ==================== 核心接口：问答 ====================
@app.post("/ask")
def ask(request: QueryRequest):
    """
    接收用户问题，返回 RAG 生成的答案

    - 请求体示例: {"question": "你好", "session_id": "user_001"}
    - 返回示例: {"answer": "你好！...", "session_id": "user_001"}
    """
    try:
        # 根据传入的 session_id 动态配置会话
        # 这样不同用户的历史记录是隔离的
        config = {"configurable": {"session_id": request.session_id}}

        # 调用 RAG 链，传入用户问题和会话配置
        # chain.invoke 会触发：检索 -> 生成 -> 返回
        result = rag_service.chain.invoke(
            {"input": request.question},
            config=config
        )

        # 返回答案和会话ID（方便前端确认当前会话）
        return {
            "answer": result,
            "session_id": request.session_id
        }

    except Exception as e:
        # 记录错误日志（便于排查问题）
        logger.error(f"RAG 调用失败: {e}")
        # 抛出 HTTP 500 错误，但不暴露内部错误细节
        # 这是工程上的安全实践
        raise HTTPException(
            status_code=500,
            detail="服务繁忙，请稍后重试"
        )


# ==================== 健康检查接口 ====================
@app.get("/health")
def health():
    """
    健康检查接口，用于监控服务是否正常运行
    部署时负载均衡器会定期访问这个接口
    """
    return {"status": "ok"}