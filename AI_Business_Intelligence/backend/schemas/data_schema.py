from pydantic import BaseModel, Field
class Credentials(BaseModel): username: str = Field(min_length=3, max_length=80); password: str = Field(min_length=6)
class PredictIn(BaseModel): dataset_id: int; months: int = Field(3, ge=1, le=12)
class ChatIn(BaseModel): question: str = Field(min_length=2, max_length=500); dataset_id: int
