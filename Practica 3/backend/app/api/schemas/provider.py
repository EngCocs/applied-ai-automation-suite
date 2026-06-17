from pydantic import BaseModel, Field

class ProviderBase(BaseModel):
    name: str = Field(..., description="Nombre comercial del proveedor", max_length=100)
    nit: str = Field(..., description="NIT (Número de Identificación Tributaria) único", max_length=50)
    contact_email: str = Field(..., description="Correo electrónico de contacto principal", max_length=100)

class ProviderCreate(ProviderBase):
    pass

class ProviderUpdate(BaseModel):
    name: str | None = Field(None, description="Nuevo nombre comercial", max_length=100)
    nit: str | None = Field(None, description="Nuevo NIT único", max_length=50)
    contact_email: str | None = Field(None, description="Nuevo correo electrónico de contacto", max_length=100)

class ProviderResponse(ProviderBase):
    id: int

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "Distribuidora Industrial S.A.",
                "nit": "8127394-1",
                "contact_email": "ventas@distribuidora.com"
            }
        }
