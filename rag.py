from file_history_store import get_history
from  vector_storces import VectorStorceService
from  langchain_community.embeddings import DashScopeEmbeddings
import config_data as config
from  langchain_core.prompts import ChatPromptTemplate,MessagesPlaceholder
from  langchain_community.chat_models import ChatTongyi
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables.history import RunnableWithMessageHistory
import config_data as config
def print_prompt(prompt):
    print(prompt.to_string())
    print("=" * 20)
    return prompt
class RagService(object):
    def __init__(self):
        self.vector_service=VectorStorceService(
            embedding=DashScopeEmbeddings(model =config.embedding_model_name)
        )
        self.prompt_template =ChatPromptTemplate(
            [
                ("system", "你是一个专业的智能客服助手。请严格基于以下参考资料回答用户问题。\n\n"
                           "参考资料：{context}\n\n"
                           "规则：\n"
                           "1. 如果参考资料中有相关信息，请基于资料简洁、准确地回答\n"
                           "2. 如果参考资料中没有相关信息，请明确告知用户'当前知识库中没有找到相关内容'\n"
                           "3. 不要编造或猜测答案\n\n"
                           "用户的历史对话："),
                MessagesPlaceholder("history"),
                ("user", "请回答用户提问：{input}")
            ]
        )
        self.chat_model =ChatTongyi(model =config.chat_model_name)
        self.chain =self.__get_chain()

    def __get_chain(self):
        #获取最终执行链
        retriever =self.vector_service.get_retriever()

        def format_document(docs):
            if not docs:
                return "未找到相关参考资料"
            return "\n\n---\n\n".join([doc.page_content for doc in docs])
        def format_for_retriever(value):#字典的value取出来转字符串,为检索器做格式化
            return value["input"]
        def format_for_prompt_template(value):#为提示词做格式化
            new_value ={}
            new_value["input"]=value["input"]["input"]
            new_value["context"]=value["context"]
            new_value["history"]=value["input"]["history"]
            return new_value
        #获取向量检索器链
        # retriever :书如：用户的提问 str                 输出：向量库的检索结果 list【document】
        # prompt：输入：用户的提问 +向量库的检索结果 dict    输出：完整的提示词 PromptValue
        #RunnablePassthrough(),将用户消息转为list【document】
        chain =({"input":RunnablePassthrough(),
                "context":RunnableLambda(format_for_retriever)|retriever|format_document}#retriever要输入的字符串，RunnableLambda(temp1)提供的是字典
                |RunnableLambda(format_for_prompt_template)|self.prompt_template|print_prompt|self.chat_model|StrOutputParser()#字典可以入链
                )
        conversation_chain=RunnableWithMessageHistory(
            chain,
            get_history,
            input_messages_key="input",
            history_messages_key="history"
        )
        return conversation_chain
    # 固定格式，添加langchain的配置，为当前配置所属的session_id
session_config = {"configurable":
                          {"session_id":"user_001"}}
if __name__ == "__main__":
    res = RagService().chain.invoke({"input":"我的身高170厘米，尺码推荐"},session_config)
    print(res)