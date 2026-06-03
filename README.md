RAG智能客服系统
基于LangChain的RAG（检索增强生成）智能客服系统，支持文档上传、向量检索、多轮对话记忆。
✨ 核心功能
- **文档上传与解析**：支持TXT文档上传，自动提取文本内容
- **文本智能分割**：按chunk_size=500、overlap=50进行分块，平衡信息完整性与检索效率
- **向量化存储**：通过通义千问Embedding模型将文本向量化，存入Chroma向量数据库
- **相似度检索**：用户提问时检索最相关的文档片段（top_k=1）
- **LLM生成回答**：结合检索结果与用户问题，调用通义千问生成答案
- **MD5去重机制**：避免重复上传相同内容，节省存储与计算资源
- **多轮对话记忆**：基于文件持久化存储，支持session_id区分不同用户会话
- **Web交互界面**：Streamlit实现，提供文件上传和流式问答体验
 🛠️ 技术栈

| 分类 | 技术 |
|------|------|
| 框架 | LangChain、Streamlit |
| 后端 | FastAPI |
| 向量数据库 | Chroma |
| Embedding模型 | DashScope text-embedding-v4 |
| 大模型 | 通义千问 |
| 编程语言 | Python |
 📁 项目结构
├── app_file_uploader.py # 知识库上传服务（Streamlit）
├── app_qa.py # 智能问答服务（Streamlit）
├── api2.py # FastAPI后端接口
├── rag.py # RAG核心链：检索+生成
├── knowledge_base.py # 知识库管理：上传、分割、向量化、MD5去重
├── vector_storces.py # 向量数据库：Chroma封装
├── file_history_store.py # 对话历史：文件持久化存储
├── config_data.py # 配置文件：参数统一管理
└── requirements.txt # 依赖列表
text
 🔧 快速开始
 1. 安装依赖
```bash
pip install -r requirements.txt
2. 配置API密钥
bash
export DASHSCOPE_API_KEY=your_api_key
3. 启动服务
bash
# 启动知识库上传服务
streamlit run app_file_uploader.py
# 启动问答服务（另一终端）
streamlit run app_qa.py
# 或启动FastAPI后端
uvicorn api2:app --reload
4. 使用流程
打开知识库上传页面，上传TXT文档
打开问答页面，输入问题测试
🎯 项目亮点
完整RAG闭环：从文档上传到向量化存储再到检索生成，全流程实现
MD5去重设计：避免知识库冗余，体现工程思维
多轮对话记忆：支持session_id隔离不同用户，可扩展为多租户
模块化架构：配置分离、各模块职责清晰，便于维护和扩展
双模式交互：Streamlit界面 + FastAPI接口，兼顾演示与集成
📝 示例问答
知识库内容（尺码推荐.txt）：
身高170-178cm，体重130-150斤，建议尺码XL
用户提问：
我身高175，体重140斤，穿什么尺码？
系统回答：
根据尺码表，身高170-178cm、体重130-150斤建议选择XL尺码。
