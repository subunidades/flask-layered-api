from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, SecretStr

Email = Annotated[EmailStr, AfterValidator(str.lower)]


class UpdateEmailSchema(BaseModel):
    email: Email
    current_password: SecretStr = Field(max_length=128)


class RegisterSchema(BaseModel):
    email: Email
    password: SecretStr = Field(min_length=12, max_length=128)


class LoginSchema(BaseModel):
    email: Email
    password: SecretStr = Field(max_length=128)


class UserResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str
    is_active: bool
