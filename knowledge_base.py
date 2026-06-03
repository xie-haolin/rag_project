#知识库
import os

from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from datetime import datetime
from langchain_text_splitters import RecursiveCharacterTextSplitter
import config_data as config
import hashlib#导哈希库，将字符串转MD5
#检查传入的MD5字符串是否已经被处理过了
def check_md5(md5_str:str):
    if not os.path.exists(config.md5_path):
        #文件不存在，return False，文件未存在，true ，文件存在,已有记录
        open(config.md5_path,'w',encoding='utf-8').close()
        #不存在则创建
        return False
    else:
        for line in open(config.md5_path,'r',encoding='utf-8').readlines():
            line = line.strip()#处理字符串前后空格和回车
            if line ==md5_str:
                return True#已处理过
        return False


#将传入的MD5字符串保存在文件里
def save_md5(md5_str):
    with open(config.md5_path,'a',encoding='utf-8') as f:
        f.write(md5_str +'\n')



#将传入的字符串转化为MD5字符串
def get_string_md5(input_str:str,encoding ='utf-8'):
    #将字符串转换为bytes字节数据
    str_bytes =input_str.encode(encoding=encoding)
    #创建MD5对象
    md5_obj =hashlib.md5()#得到MD5对象
    md5_obj.update(str_bytes)#更新内容，
    md5_hex =md5_obj.hexdigest()#得到MD5的十六进制
    return md5_hex

class KnoledgeBaseService(object):
    def __init__(self):
        #如果文件夹存在则创建，不存在则跳过
        os.makedirs(config.persist_directory,exist_ok=True)
        self.chroma = Chroma(
        collection_name =config.collection_name,#数据库表名
        embedding_function=DashScopeEmbeddings(model = "text-embedding-v4"),
        persist_directory=config.persist_directory#数据库本地的存储文件夹
        )#向量存储的实例，chroma数据库对象

        self.splite = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,#分割后文本段最大长度
            chunk_overlap=config.chunk_overlap,#连续文本段之前的字符重叠数量
            separators =config.separators,#自然段落划分的符号
            length_function=len, #使用python的len函数
        )#文本分割器的对象
    def upload_by_str(self,data,filename):
        #将传入的字符串进行向量化，存入向量数据库中
        md5_hex =get_string_md5(data)
        if check_md5(md5_hex):
            return "[跳过]内容已经存在知识库里"
        if len(data) >config.max_split_char_number:
            knoledge_chunk:list[str] =self.splite.split_text(data)#列表里面有多个字符串
        else:
            knoledge_chunk =[data]#一个元素放到列表里
        metadata ={
            "source":filename,
            "creat_time":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operator":"小林",
        }
        if self.chroma:
            self.chroma.add_texts(    #内容加载到向量库中
            knoledge_chunk,
            metadatas =[metadata for _ in knoledge_chunk]#每一个文本分块，都绑定一份相同的元数据
        )
        save_md5(md5_hex)
        return "[成功]内容已经成功载入向量库"
