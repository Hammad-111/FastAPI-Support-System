from pydantic import BaseModel


class UserSignup(BaseModel):
    email: str
    password: str
    role: str = "user"


class UserOut(BaseModel):
    id: int
    email: str
    role: str

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
