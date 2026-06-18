from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    username: str = Field(..., description="Nombre de usuario único", max_length=50)
    email: str = Field(..., description="Correo electrónico único", max_length=100)
    password: str = Field(..., description="Contraseña (mínimo 6 caracteres)", min_length=6)

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
