from pydantic import BaseModel, Field


class ChannelModel(BaseModel):
    id: int = Field(..., alias="_id")
    chat_name: str
    blacklist: list = []
    whitelist: list = []
