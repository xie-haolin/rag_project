from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import message_to_dict, BaseMessage, messages_from_dict
import json
import os
from typing import Sequence
from langchain_core.runnables.history import RunnableWithMessageHistory
def get_history(session_id: str):
    return FileChatMessageHistory(session_id,"./chat_history")

class FileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, session_id, storage_path):
        self.session_id = session_id  # 移除多余逗号,会话id
        self.storage_path = storage_path  # 移除多余逗号，不同会话id的存储文件，所在的文件夹路径
        # 拼接完整文件路径（建议加.json后缀，便于识别）
        self.file_path = os.path.join(self.storage_path,self.session_id)
        # 修复括号嵌套错误：exist_ok是os.makedirs的参数，不是os.path.dirname的
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)#确保文件夹存在

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        all_message = list(self.messages)  # 已有的消息列表
        all_message.extend(messages)  # 合并新消息
        # 消息对象转字典
        new_messages = [message_to_dict(message) for message in all_message]#数据同步写入本地文件
        #为了方便，可以将basemessage消息转字典，借助json模块以json字符串写入文件
        # 修复：用json.dump写入文件（而非json.dumps）
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(new_messages, f)

    @property#将message方法变成成员属性
    def messages(self) -> list[BaseMessage]:
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                messages_data = json.load(f)
                return messages_from_dict(messages_data)
        except FileNotFoundError:
            return []

    def clear(self) -> None:
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump([], f)
