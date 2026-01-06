from pydantic import BaseModel, Field, computed_field


class User(BaseModel):
    id: int
    username: str
    role: str = "user"

    @computed_field
    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    username: str
    password: str


class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "user"


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
