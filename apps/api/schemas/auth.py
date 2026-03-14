from pydantic import BaseModel, Field
class TokenResponse(BaseModel):
    access_token: str = Field()
    token_type: str = Field(default="bearer")
class LoginRequest(BaseModel):
    username: str
    password: str
class MeResponse(BaseModel):
    id: int
    username: str
    email: str
