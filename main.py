from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import MedicalStaff
from schemas import (
    MedicalRegister,
    MedicalLogin,
    PrescriptionCreate,
    PrescriptionResponse,
    TokenResponse
)
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token
)


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="MedCare E-Prescription API"
)


security = HTTPBearer()


@app.post(
    "/api/v1/medical/register"
)
def register_medical_staff(
    staff: MedicalRegister,
    db: Session = Depends(get_db)
):
    existing_staff = db.query(MedicalStaff).filter(
        MedicalStaff.username == staff.username
    ).first()

    if existing_staff:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    hashed_password = hash_password(
        staff.password
    )

    new_staff = MedicalStaff(
        username=staff.username,
        hashed_password=hashed_password,
        role=staff.role
    )

    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)

    return {
        "message": "Đăng ký tài khoản thành công",
        "username": new_staff.username,
        "role": new_staff.role
    }


@app.post(
    "/api/v1/medical/login",
    response_model=TokenResponse
)
def login_medical_staff(
    staff: MedicalLogin,
    db: Session = Depends(get_db)
):
    db_staff = db.query(MedicalStaff).filter(
        MedicalStaff.username == staff.username
    ).first()

    if db_staff is None:
        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    password_correct = verify_password(
        staff.password,
        db_staff.hashed_password
    )

    if not password_correct:
        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    access_token = create_access_token(
        db_staff.username,
        db_staff.role
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    payload = verify_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Token không hợp lệ hoặc đã hết hạn"
        )

    username = payload.get("sub")
    role = payload.get("role")

    if username is None or role is None:
        raise HTTPException(
            status_code=401,
            detail="Token không hợp lệ hoặc đã hết hạn"
        )

    return {
        "username": username,
        "role": role
    }


@app.post(
    "/api/v1/prescriptions",
    response_model=PrescriptionResponse
)
def create_prescription(
    prescription: PrescriptionCreate,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "doctor":
        raise HTTPException(
            status_code=403,
            detail="Bạn không có quyền tạo đơn thuốc"
        )

    return {
        "message": "Tạo đơn thuốc thành công",
        "data": {
            "doctor": current_user["username"],
            "patient_name": prescription.patient_name,
            "medicine": prescription.medicine,
            "dosage": prescription.dosage
        }
    }


@app.get(
    "/api/v1/prescriptions/view",
    response_model=dict
)
def view_prescriptions(
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "Xem đơn thuốc thành công",
        "user": current_user["username"],
        "role": current_user["role"],
        "data": [
            {
                "prescription_id": 1,
                "patient_name": "Nguyễn Văn A",
                "medicine": "Paracetamol",
                "dosage": "500mg"
            },
            {
                "prescription_id": 2,
                "patient_name": "Trần Thị B",
                "medicine": "Amoxicillin",
                "dosage": "500mg"
            }
        ]
    }