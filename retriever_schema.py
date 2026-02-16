from pydantic import BaseModel, Field

class DocumentInput(BaseModel):
    question: str = Field()