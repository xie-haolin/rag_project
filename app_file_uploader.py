#基于streamlit完成WEB网页上传服务
import time

import streamlit as st
from knowledge_base import KnoledgeBaseService
#添加网页标题,进去的命令，用命令提示符输入：cd D:\AI大模型\RAG项目案例\data
# streamlit run app_file_uploader.py
#streamlit,当web元素发生变化是，代码重新执行一遍
st.title("知识库更新服务")
#file_uploader
uploader_file =st.file_uploader(
    "请上传TXT文件",
    type=['txt'],
    accept_multiple_files=False,#false表示仅支持一个文件上传
)
service =KnoledgeBaseService()
#session_state就是一个字典
if "service" not in st.session_state:
    st.session_state["service"]=KnoledgeBaseService()


if uploader_file is not None:
    #提取文件的消息
    file_name =uploader_file.name
    file_type =uploader_file.type
    file_size =uploader_file.size /1024 #kb
    st.subheader(f"文件名：{file_name}")
    st.write(f"格式：{file_type} | 大小:{file_size:.2f}KB")
    #get_value -> bytes ->decoade("utf-8")
    text =uploader_file.getvalue().decode("utf-8")
    with st.spinner("加载数据库中......."):#在spinner代码执行中，会有一个转圈动画
        time.sleep(1)
        result =st.session_state["service"].upload_by_str(text,file_name)
        st.write(result)