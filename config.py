# -*- coding: utf-8 -*-
from functools import lru_cache
from pydantic import  Field
from pydantic_settings import BaseSettings

from typing import Optional
from io import StringIO
import io
import os
from contextlib import contextmanager
from dotenv.main import DotEnv
from dotenv import load_dotenv
# Load environment variables from .env file 
load_dotenv(encoding="utf-8", verbose=True)

cwd = os.getcwd()
root_path = os.path.join(cwd)


def my_get_stream(self):
    if isinstance(self.dotenv_path, StringIO):
        yield self.dotenv_path
    elif os.path.isfile(self.dotenv_path):
        with io.open(self.dotenv_path, encoding="utf-8") as stream:
            yield stream
    else:
        if self.verbose:
            pass
        yield StringIO("")


DotEnv._get_stream = contextmanager(my_get_stream)


class Settings(BaseSettings):
    ENVIRONMENT : str= os.getenv("ENVIRONMENT")

    class Config:
        ENVIRONMENT : str= os.getenv("ENVIRONMENT")
        env_file = os.path.join(root_path, ".env." + ENVIRONMENT)
        case_sensitive = True
        print("env_file", env_file)


class GetConfig(Settings):
    # Server Configuration
    ENVIRONMENT: str = Field(None, env="ENVIRONMENT")
    HOST: str = Field(None, env="HOST")
    PORT: int = Field(None, env="PORT")
    SECRET_KEY: str = Field(None, env="SECRET_KEY")
    ALGORITHM: str = Field(None, env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        None, env="ACCESS_TOKEN_EXPIRE_MINUTES"
        )

    # Azure Open AI Model Deployment Names
    AZURE_GPT_4_DEPLOYMENT: str = Field(
        "", env="AZURE_GPT_4_DEPLOYMENT"
        )
    AZURE_TEXT_EMBEDDING_ADA_002_DEPLOYMENT: str = Field(
        "", env="AZURE_TEXT_EMBEDDING_ADA_002_DEPLOYMENT"
    )
    
    #
    
    AZURE_GPT_4_VERSION: str = Field(
        "", env="AZURE_GPT_4_VERSION"
    )
    # Azure Open AI Keys(GPT 4 128K)
    AZURE_OPEN_AI_KEY: str = Field("", env="AZURE_OPEN_AI_KEY")
    AZURE_OPEN_AI_ENDPOINT: str = Field("", env="AZURE_OPEN_AI_ENDPOINT")

class FactoryConfig:
    """Returns a config instance dependending on the ENV_STATE variable."""

    def __init__(self, env_state: Optional[str]):
        self.env_state = env_state

    def __call__(self):
        return GetConfig()


# @lru_cache()
def get_configs():
    from dotenv import load_dotenv

    load_dotenv(encoding="utf-8", verbose=True)
    return FactoryConfig(Settings().ENVIRONMENT)()


configs = get_configs()

# Azure Open AI Model Deployment Names
os.environ["AZURE_GPT_4_DEPLOYMENT"] = configs.AZURE_GPT_4_DEPLOYMENT
os.environ["AZURE_GPT_4_VERSION"] = configs.AZURE_GPT_4_VERSION
os.environ["AZURE_TEXT_EMBEDDING_ADA_002_DEPLOYMENT"] = configs.AZURE_TEXT_EMBEDDING_ADA_002_DEPLOYMENT

# Azure Open AI Keys(GPT-4 128K)
os.environ["AZURE_OPEN_AI_KEY"] = configs.AZURE_OPEN_AI_KEY
os.environ["AZURE_OPEN_AI_ENDPOINT"] = configs.AZURE_OPEN_AI_ENDPOINT








# # Azure Document Intelligence
# os.environ["AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT"] = configs.AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT
# os.environ["AZURE_DOCUMENT_INTELLIGENCE_KEY"] = configs.AZURE_DOCUMENT_INTELLIGENCE_KEY

