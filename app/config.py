#建一个"配置对象"，把 .env 里的连接串读进 Python 程序。​

"""
class Settings(BaseSettings):
定义一个配置类，继承 BaseSettings——这个基类带"自动读 .env"的超能力。


model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
告诉它：从 .env 文件读配置，文件编码是 UTF-8（有中文时不出乱码）。


database_url: str
声明"我要读 .env 里一个叫 DATABASE_URL 的变量，它是字符串类型"。

变量名不区分大小写：.env 里写的是 DATABASE_URL，代码里写小写 database_url，pydantic 会自动对上
如果 .env 里没有这个变量，程序启动就会报错——相当于强制检查配置齐全
"""
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    database_url: str

settings = Settings()