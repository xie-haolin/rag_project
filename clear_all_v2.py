# clear_all.py
import sys
sys.path.append(r'D:\AI大模型\RAG项目案例\data')

from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
import config_data as config

# 连接数据库
vector_store = Chroma(
    collection_name=config.collection_name,
    embedding_function=DashScopeEmbeddings(model=config.embedding_model_name),
    persist_directory=config.persist_directory
)

# 获取所有文档ID
all_ids = vector_store.get()['ids']
print(f"找到 {len(all_ids)} 条文档")

# 删除所有文档
if all_ids:
    vector_store.delete(all_ids)
    print("已清空所有文档！")
else:
    print("数据库已经是空的")

# 验证
remaining = vector_store.get()['ids']
print(f"剩余文档: {len(remaining)}")
