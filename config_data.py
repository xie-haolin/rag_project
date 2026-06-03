#这个python文件存变量
md5_path = "./md5.text"
collection_name ="rag"
persist_directory ='./chroma_db'
chunk_size =500
chunk_overlap =50
separators = ["\n\n","\n",".","?","!","。","！"," ",""]
max_split_char_number =1000 #文本分割预祝
similarity_threshold =1#检索匹配的文档数量
embedding_model_name="text-embedding-v4"
chat_model_name="qwen3-max"
session_config = {"configurable":
                {"session_id":"user_001"}}