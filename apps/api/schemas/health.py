from pydantic import BaseModel, Field
class HealthResponse(BaseModel):
    status: str = Field()
    service: str = Field()
    environment: str = Field()
