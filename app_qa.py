import time
from rag import RagService
import streamlit as st
import config_data as config
st.title("智能客服")
st.divider()#分割符
#添加网页标题,进去的命令，用命令提示符输入：cd D:\AI大模型\RAG项目案例\data
# streamlit run app_qa.py
#streamlit,当web元素发生变化是，代码重新执行一遍
#在页面最下方提供用户输入框
if "message"  not in st.session_state:

    st.session_state["rag"]=RagService()#防止每次都要加载一遍，浪费内存
if "message" not in st.session_state:#记录历史对话
    st.session_state["message"]=[{"role":"assistant","content":"你好，有什么可以帮助你"}]#开头先进行询问


for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])
prompt =st.chat_input()#用户输入
if prompt:
    st.chat_message("user").write(prompt)#为用户提供聊天输入框，输出用户的问题
    st.session_state["message"].append({"role": "user", "content": prompt})
    ai_res_list=[]#AI消息记录在这里
    with st.spinner("AI思考中..."):#加一个转圈动画
        res_stream =st.session_state["rag"].chain.stream({"input":prompt},config.session_config)
        #返回一个stream迭代器
        #这一行是输入
        #这里使用抓包器
        #yield
        def capture(generator,cache_list):#generator生成器,参数为res_stream,ai_res_list
            for chunk in generator:#在generator生成器中循环片段，yield表达式又推出一个迭代器，原样不动进来，原样不动出去
                cache_list.append(chunk)
                yield chunk

        st.chat_message("assistant").write_stream(capture(res_stream,ai_res_list))
        # 这一行是输入
        st.session_state["message"].append({"role":"assistant","content":"".join(ai_res_list)})
        #"".join(ai_res_list)作用：把ai_res_list字符串连成一个整体字符串，中间用空字符串连接
        #这一行是历史AI回复记录
