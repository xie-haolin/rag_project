"""
RAG 问答服务 - FastAPI 后端接口 + 网页界面
"""
#cd D:\AI -model\RAG-project\data
#uvicorn api2:app --reload

import time
import logging
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from fastapi import File, UploadFile
from knowledge_base import KnoledgeBaseService
from rag import RagService, session_config
from fastapi.responses import HTMLResponse, StreamingResponse
import config_data as config
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
#创建FASTAPI应用实例
app = FastAPI(
    title="RAG 问答服务",
    description="基于 FastAPI + RAG 的智能问答后端",
    version="1.0.0"
)

rag_service = RagService()
#中间件，拦截每一个请求
@app.middleware("http")
async def log_requests(request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s")
    return response

#添加上传文档的API接口
knowledge_service = KnoledgeBaseService()
@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """上传TXT文档到知识库"""
    if not file.filename.endswith('.txt'):
        raise HTTPException(status_code=400, detail="只支持 TXT 文件")

    content = await file.read()
    text = content.decode('utf-8')
    result = knowledge_service.upload_by_str(text, file.filename)

    return {"status": "success", "message": result}

#请求体模型，定义 POST 请求的数据格式
class QueryRequest(BaseModel):
    question: str
    session_id: str = "user_001"

#POST接口，
#作用：核心问答接口。

'''输入：用户的 question（问题）+ session_id（会话ID）

处理：调用 RAG 服务，检索知识库 + LLM 生成答案

输出：JSON 格式 {"answer": "xxx", "session_id": "xxx"}'''
@app.post("/ask")
def ask(request: QueryRequest):
    try:
        config = {"configurable": {"session_id": request.session_id}}
        result = rag_service.chain.invoke(
            {"input": request.question},
            config=config
        )
        return {
            "answer": result,
            "session_id": request.session_id
        }
    except Exception as e:
        logger.error(f"RAG 调用失败: {e}")
        raise HTTPException(status_code=500, detail="服务繁忙，请稍后重试")

# 新增：流式输出接口
@app.post("/ask/stream")
async def ask_stream(request: QueryRequest):
    async def generate():
        config = {"configurable": {"session_id": request.session_id}}
        for chunk in rag_service.chain.stream({"input": request.question}, config=config):
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(generate(), media_type="text/event-stream")

# 新增：统计接口
@app.get("/stats")
def get_stats():
    return {
        "total_documents": 0,
        "total_chunks": 0,
        "collection_name": config.collection_name
    }
#作用：健康检查接口
@app.get("/health")
def health():
    return {"status": "ok"}

# GET 接口：/（返回 HTML 网页）
@app.get("/", response_class=HTMLResponse)
def index():
    return """
    
    
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RAG 智能客服问答系统</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);#修改背景颜色
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            width: 100%;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 {
            font-size: 28px;
            margin-bottom: 10px;
        }
        .header p {
            opacity: 0.9;
            font-size: 14px;
        }
        .chat-area {
            height: 400px;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
            display: flex;
            flex-direction: column;
            gap: 15px;
        }
        .message {
            display: flex;
            margin-bottom: 10px;
        }
        .message.user {
            justify-content: flex-end;
        }
        .message.assistant {
            justify-content: flex-start;
        }
        .bubble {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 18px;
            word-wrap: break-word;
            line-height: 1.5;
        }
        .user .bubble {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);#用户气泡颜色
            color: white;
            border-bottom-right-radius: 4px;
        }
        .assistant .bubble {
            background: white;
            color: #333;
            border: 1px solid #e0e0e0;
            border-bottom-left-radius: 4px;#AI气泡颜色
        }
        .input-area {
            padding: 20px;
            background: white;
            border-top: 1px solid #e0e0e0;
            display: flex;
            gap: 10px;
        }
        .input-area input {
            flex: 1;
            padding: 12px 16px;
            border: 1px solid #e0e0e0;
            border-radius: 25px;
            font-size: 14px;
            outline: none;
        }
        .input-area input:focus {
            border-color: #667eea;
        }
        .input-area button {
            padding: 12px 24px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 500;
        }
        .input-area button:hover {
            opacity: 0.9;
        }
        .clear-btn {
            background: #f0f0f0;
            color: #666;
        }
        .clear-btn:hover {
            background: #e0e0e0;
        }
        .loading {
            color: #999;
            font-style: italic;
            padding: 8px 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 RAG 智能客服问答系统</h1>
            <p>基于检索增强生成技术，智能回答你的问题</p>
        </div>
        <div class="chat-area" id="chatArea">
            <div class="message assistant">
                <div class="bubble">你好！我是 RAG 智能问答助手。<br>你可以问我任何问题，我会基于知识库给你准确的回答。</div>
            </div>
        </div>
        <div class="input-area">
            <input type="text" id="questionInput" placeholder="输入你的问题..." onkeypress="handleKeyPress(event)">
            <button onclick="sendQuestion()">发送</button>
            <button onclick="clearChat()" class="clear-btn">清空对话</button>
        </div>
    </div>

    <script>
        var messages = [
            { role: "assistant", content: "你好！我是 RAG 智能问答助手。\\n你可以问我任何问题，我会基于知识库给你准确的回答。" }
        ];
        // 检查本地是否有保存的 session_id
        var sessionId = localStorage.getItem('rag_session_id');
        if (!sessionId) {
        sessionId = "web_user_" + Date.now();
        localStorage.setItem('rag_session_id', sessionId);
        }
        var chatArea = document.getElementById('chatArea');
        var questionInput = document.getElementById('questionInput');

        function renderMessages() {
            chatArea.innerHTML = '';
            for (var i = 0; i < messages.length; i++) {
                var msg = messages[i];
                var messageDiv = document.createElement('div');
                messageDiv.className = 'message ' + msg.role;
                var bubble = document.createElement('div');
                bubble.className = 'bubble';
                bubble.textContent = msg.content;
                messageDiv.appendChild(bubble);
                chatArea.appendChild(messageDiv);
            }
            chatArea.scrollTop = chatArea.scrollHeight;
        }

        function addMessage(role, content) {
            messages.push({ role: role, content: content });
            renderMessages();
        }

        function showLoading() {
            var loadingDiv = document.createElement('div');
            loadingDiv.className = 'message assistant';
            loadingDiv.id = 'loadingMessage';
            var bubble = document.createElement('div');
            bubble.className = 'bubble loading';
            bubble.textContent = '思考中...';
            loadingDiv.appendChild(bubble);
            chatArea.appendChild(loadingDiv);
            chatArea.scrollTop = chatArea.scrollHeight;
        }

        function removeLoading() {
            var loading = document.getElementById('loadingMessage');
            if (loading) {
                loading.remove();
            }
        }

        function sendQuestion() {
            var question = questionInput.value.trim();
            if (question === '') return;
            questionInput.value = '';
            addMessage('user', question);
            showLoading();
            fetch('/ask', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question: question, session_id: sessionId })
            })
            .then(function(response) {
                return response.json();
            })
            .then(function(data) {
                removeLoading();
                if (data.answer) {
                    addMessage('assistant', data.answer);
                } else {
                    addMessage('assistant', '抱歉，服务出现了一些问题，请稍后再试。');
                }
            })
            .catch(function(error) {
                console.error('请求失败:', error);
                removeLoading();
                addMessage('assistant', '网络连接失败，请检查服务是否正常运行。');
            });
        }

        function clearChat() {
            messages = [
                { role: "assistant", content: "对话已清空，有什么可以帮你的吗？" }
            ];
            renderMessages();
        }

        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendQuestion();
            }
        }

        window.onload = function() {
            questionInput.focus();
        };
    </script>
</body>
</html>
    """