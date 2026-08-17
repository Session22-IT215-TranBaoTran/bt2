from typing import Literal

from pydantic import BaseModel


class MedicalRegister(BaseModel):
    username: str
    password: str
    role: Literal["doctor", "pharmacist"]


class MedicalLogin(BaseModel):
    username: str
    password: str


class PrescriptionCreate(BaseModel):
    patient_name: str
    medicine: str
    dosage: str


class PrescriptionResponse(BaseModel):
    message: str
    data: dict


class TokenResponse(BaseModel):
    access_token: str
    token_type: str