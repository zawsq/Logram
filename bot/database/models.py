from pydantic import BaseModel


class ChannelModel(BaseModel):
    chat_id: int
    chat_name: str
