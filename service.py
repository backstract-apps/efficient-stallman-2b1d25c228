from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_patients(
    request: Request,
    db: Session,
):

    query = db.query(models.Patients)

    patients_all = query.all()
    patients_all = (
        [new_data.to_dict() for new_data in patients_all]
        if patients_all
        else patients_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_all": patients_all},
    }
    return res


async def get_tax_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.TaxCategories)

    tax_categories_all = query.all()
    tax_categories_all = (
        [new_data.to_dict() for new_data in tax_categories_all]
        if tax_categories_all
        else tax_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_categories_all": tax_categories_all},
    }
    return res


async def get_drug_interaction_rules(
    request: Request,
    db: Session,
):

    query = db.query(models.DrugInteractionRules)

    drug_interaction_rules_all = query.all()
    drug_interaction_rules_all = (
        [new_data.to_dict() for new_data in drug_interaction_rules_all]
        if drug_interaction_rules_all
        else drug_interaction_rules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_interaction_rules_all": drug_interaction_rules_all},
    }
    return res


async def get_drug_interaction_rules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DrugInteractionRules)
    query = query.filter(and_(models.DrugInteractionRules.id == id))

    drug_interaction_rules_one = query.first()

    drug_interaction_rules_one = (
        (
            drug_interaction_rules_one.to_dict()
            if hasattr(drug_interaction_rules_one, "to_dict")
            else vars(drug_interaction_rules_one)
        )
        if drug_interaction_rules_one
        else drug_interaction_rules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_interaction_rules_one": drug_interaction_rules_one},
    }
    return res


async def post_drug_interaction_rules(
    request: Request,
    db: Session,
    raw_data: schemas.PostDrugInteractionRules,
):
    medicine_a_id: Union[int, float] = raw_data.medicine_a_id
    medicine_b_id: Union[int, float] = raw_data.medicine_b_id
    severity: str = raw_data.severity
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "severity": severity,
        "description": description,
        "created_at_dt": created_at_dt,
        "medicine_a_id": medicine_a_id,
        "medicine_b_id": medicine_b_id,
    }
    new_drug_interaction_rules = models.DrugInteractionRules(**record_to_be_added)
    db.add(new_drug_interaction_rules)
    db.commit()
    db.refresh(new_drug_interaction_rules)
    drug_interaction_rules_inserted_record = new_drug_interaction_rules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "drug_interaction_rules_inserted_record": drug_interaction_rules_inserted_record
        },
    }
    return res


async def put_drug_interaction_rules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDrugInteractionRulesId,
):
    id: str = raw_data.id
    medicine_a_id: Union[int, float] = raw_data.medicine_a_id
    medicine_b_id: Union[int, float] = raw_data.medicine_b_id
    severity: str = raw_data.severity
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DrugInteractionRules)
    query = query.filter(and_(models.DrugInteractionRules.id == id))
    drug_interaction_rules_edited_record = query.first()

    if drug_interaction_rules_edited_record:
        for key, value in {
            "id": id,
            "severity": severity,
            "description": description,
            "created_at_dt": created_at_dt,
            "medicine_a_id": medicine_a_id,
            "medicine_b_id": medicine_b_id,
        }.items():
            setattr(drug_interaction_rules_edited_record, key, value)

        db.commit()

        db.refresh(drug_interaction_rules_edited_record)

        drug_interaction_rules_edited_record = (
            drug_interaction_rules_edited_record.to_dict()
            if hasattr(drug_interaction_rules_edited_record, "to_dict")
            else vars(drug_interaction_rules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "drug_interaction_rules_edited_record": drug_interaction_rules_edited_record
        },
    }
    return res


async def delete_drug_interaction_rules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DrugInteractionRules)
    query = query.filter(and_(models.DrugInteractionRules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        drug_interaction_rules_deleted = record_to_delete.to_dict()
    else:
        drug_interaction_rules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_interaction_rules_deleted": drug_interaction_rules_deleted},
    }
    return res


async def get_sale_line_items(
    request: Request,
    db: Session,
):

    query = db.query(models.SaleLineItems)

    sale_line_items_all = query.all()
    sale_line_items_all = (
        [new_data.to_dict() for new_data in sale_line_items_all]
        if sale_line_items_all
        else sale_line_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_line_items_all": sale_line_items_all},
    }
    return res


async def get_sale_line_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SaleLineItems)
    query = query.filter(and_(models.SaleLineItems.id == id))

    sale_line_items_one = query.first()

    sale_line_items_one = (
        (
            sale_line_items_one.to_dict()
            if hasattr(sale_line_items_one, "to_dict")
            else vars(sale_line_items_one)
        )
        if sale_line_items_one
        else sale_line_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_line_items_one": sale_line_items_one},
    }
    return res


async def get_goods_received_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.GoodsReceivedNotes)

    goods_received_notes_all = query.all()
    goods_received_notes_all = (
        [new_data.to_dict() for new_data in goods_received_notes_all]
        if goods_received_notes_all
        else goods_received_notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"goods_received_notes_all": goods_received_notes_all},
    }
    return res


async def get_patients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Patients)
    query = query.filter(and_(models.Patients.id == id))

    patients_one = query.first()

    patients_one = (
        (
            patients_one.to_dict()
            if hasattr(patients_one, "to_dict")
            else vars(patients_one)
        )
        if patients_one
        else patients_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_one": patients_one},
    }
    return res


async def post_patients(
    request: Request,
    db: Session,
    raw_data: schemas.PostPatients,
):
    name: str = raw_data.name
    birth_date_dt: str = convert_to_datetime(raw_data.birth_date_dt)
    weight_kg: float = raw_data.weight_kg
    id_document_number: str = raw_data.id_document_number
    id_type: str = raw_data.id_type
    allergies: str = raw_data.allergies
    chronic_conditions: str = raw_data.chronic_conditions
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    photo_url: str = raw_data.photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "id_type": id_type,
        "allergies": allergies,
        "photo_url": photo_url,
        "weight_kg": weight_kg,
        "birth_date_dt": birth_date_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "loyalty_points": loyalty_points,
        "chronic_conditions": chronic_conditions,
        "id_document_number": id_document_number,
    }
    new_patients = models.Patients(**record_to_be_added)
    db.add(new_patients)
    db.commit()
    db.refresh(new_patients)
    patients_inserted_record = new_patients.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_inserted_record": patients_inserted_record},
    }
    return res


async def put_patients_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPatientsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    birth_date_dt: str = convert_to_datetime(raw_data.birth_date_dt)
    weight_kg: float = raw_data.weight_kg
    id_document_number: str = raw_data.id_document_number
    id_type: str = raw_data.id_type
    allergies: str = raw_data.allergies
    chronic_conditions: str = raw_data.chronic_conditions
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    photo_url: str = raw_data.photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Patients)
    query = query.filter(and_(models.Patients.id == id))
    patients_edited_record = query.first()

    if patients_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "id_type": id_type,
            "allergies": allergies,
            "photo_url": photo_url,
            "weight_kg": weight_kg,
            "birth_date_dt": birth_date_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "loyalty_points": loyalty_points,
            "chronic_conditions": chronic_conditions,
            "id_document_number": id_document_number,
        }.items():
            setattr(patients_edited_record, key, value)

        db.commit()

        db.refresh(patients_edited_record)

        patients_edited_record = (
            patients_edited_record.to_dict()
            if hasattr(patients_edited_record, "to_dict")
            else vars(patients_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_edited_record": patients_edited_record},
    }
    return res


async def delete_patients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Patients)
    query = query.filter(and_(models.Patients.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        patients_deleted = record_to_delete.to_dict()
    else:
        patients_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_deleted": patients_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """K48L5ZecMWjAJ8xYfOPJ_hNGi2cPF2mP49apV74sUNs="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_goods_received_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GoodsReceivedNotes)
    query = query.filter(and_(models.GoodsReceivedNotes.id == id))

    goods_received_notes_one = query.first()

    goods_received_notes_one = (
        (
            goods_received_notes_one.to_dict()
            if hasattr(goods_received_notes_one, "to_dict")
            else vars(goods_received_notes_one)
        )
        if goods_received_notes_one
        else goods_received_notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"goods_received_notes_one": goods_received_notes_one},
    }
    return res


async def get_purchase_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.PurchaseOrderItems)

    purchase_order_items_all = query.all()
    purchase_order_items_all = (
        [new_data.to_dict() for new_data in purchase_order_items_all]
        if purchase_order_items_all
        else purchase_order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_order_items_all": purchase_order_items_all},
    }
    return res


async def post_goods_received_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostGoodsReceivedNotes,
):
    grn_number: str = raw_data.grn_number
    purchase_order_id: Union[int, float] = raw_data.purchase_order_id
    supplier_id: Union[int, float] = raw_data.supplier_id
    received_date_dt: str = convert_to_datetime(raw_data.received_date_dt)
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "grn_number": grn_number,
        "supplier_id": supplier_id,
        "created_at_dt": created_at_dt,
        "received_date_dt": received_date_dt,
        "purchase_order_id": purchase_order_id,
    }
    new_goods_received_notes = models.GoodsReceivedNotes(**record_to_be_added)
    db.add(new_goods_received_notes)
    db.commit()
    db.refresh(new_goods_received_notes)
    goods_received_notes_inserted_record = new_goods_received_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "goods_received_notes_inserted_record": goods_received_notes_inserted_record
        },
    }
    return res


async def put_goods_received_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGoodsReceivedNotesId,
):
    id: str = raw_data.id
    grn_number: str = raw_data.grn_number
    purchase_order_id: Union[int, float] = raw_data.purchase_order_id
    supplier_id: Union[int, float] = raw_data.supplier_id
    received_date_dt: str = convert_to_datetime(raw_data.received_date_dt)
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GoodsReceivedNotes)
    query = query.filter(and_(models.GoodsReceivedNotes.id == id))
    goods_received_notes_edited_record = query.first()

    if goods_received_notes_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "grn_number": grn_number,
            "supplier_id": supplier_id,
            "created_at_dt": created_at_dt,
            "received_date_dt": received_date_dt,
            "purchase_order_id": purchase_order_id,
        }.items():
            setattr(goods_received_notes_edited_record, key, value)

        db.commit()

        db.refresh(goods_received_notes_edited_record)

        goods_received_notes_edited_record = (
            goods_received_notes_edited_record.to_dict()
            if hasattr(goods_received_notes_edited_record, "to_dict")
            else vars(goods_received_notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "goods_received_notes_edited_record": goods_received_notes_edited_record
        },
    }
    return res


async def post_sale_line_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostSaleLineItems,
):
    sale_transaction_id: Union[int, float] = raw_data.sale_transaction_id
    batch_id: Union[int, float] = raw_data.batch_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount_amount: float = raw_data.discount_amount
    tax_rate_applied: float = raw_data.tax_rate_applied
    line_total: float = raw_data.line_total
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "batch_id": batch_id,
        "quantity": quantity,
        "line_total": line_total,
        "unit_price": unit_price,
        "medicine_id": medicine_id,
        "created_at_dt": created_at_dt,
        "discount_amount": discount_amount,
        "tax_rate_applied": tax_rate_applied,
        "sale_transaction_id": sale_transaction_id,
    }
    new_sale_line_items = models.SaleLineItems(**record_to_be_added)
    db.add(new_sale_line_items)
    db.commit()
    db.refresh(new_sale_line_items)
    sale_line_items_inserted_record = new_sale_line_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_line_items_inserted_record": sale_line_items_inserted_record},
    }
    return res


async def get_tax_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaxCategories)
    query = query.filter(and_(models.TaxCategories.id == id))

    tax_categories_one = query.first()

    tax_categories_one = (
        (
            tax_categories_one.to_dict()
            if hasattr(tax_categories_one, "to_dict")
            else vars(tax_categories_one)
        )
        if tax_categories_one
        else tax_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_categories_one": tax_categories_one},
    }
    return res


async def post_tax_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostTaxCategories,
):
    name: str = raw_data.name
    rate_pk: float = raw_data.rate_pk
    rate_ae: float = raw_data.rate_ae
    rate_uk: float = raw_data.rate_uk
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "rate_ae": rate_ae,
        "rate_pk": rate_pk,
        "rate_uk": rate_uk,
        "created_at_dt": created_at_dt,
    }
    new_tax_categories = models.TaxCategories(**record_to_be_added)
    db.add(new_tax_categories)
    db.commit()
    db.refresh(new_tax_categories)
    tax_categories_inserted_record = new_tax_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_categories_inserted_record": tax_categories_inserted_record},
    }
    return res


async def put_tax_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTaxCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    rate_pk: float = raw_data.rate_pk
    rate_ae: float = raw_data.rate_ae
    rate_uk: float = raw_data.rate_uk
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TaxCategories)
    query = query.filter(and_(models.TaxCategories.id == id))
    tax_categories_edited_record = query.first()

    if tax_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "rate_ae": rate_ae,
            "rate_pk": rate_pk,
            "rate_uk": rate_uk,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(tax_categories_edited_record, key, value)

        db.commit()

        db.refresh(tax_categories_edited_record)

        tax_categories_edited_record = (
            tax_categories_edited_record.to_dict()
            if hasattr(tax_categories_edited_record, "to_dict")
            else vars(tax_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_categories_edited_record": tax_categories_edited_record},
    }
    return res


async def delete_tax_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaxCategories)
    query = query.filter(and_(models.TaxCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tax_categories_deleted = record_to_delete.to_dict()
    else:
        tax_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tax_categories_deleted": tax_categories_deleted},
    }
    return res


async def get_purchase_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrderItems)
    query = query.filter(and_(models.PurchaseOrderItems.id == id))

    purchase_order_items_one = query.first()

    purchase_order_items_one = (
        (
            purchase_order_items_one.to_dict()
            if hasattr(purchase_order_items_one, "to_dict")
            else vars(purchase_order_items_one)
        )
        if purchase_order_items_one
        else purchase_order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_order_items_one": purchase_order_items_one},
    }
    return res


async def post_purchase_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostPurchaseOrderItems,
):
    purchase_order_id: Union[int, float] = raw_data.purchase_order_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    quantity_ordered: Union[int, float] = raw_data.quantity_ordered
    estimated_cost: float = raw_data.estimated_cost
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "medicine_id": medicine_id,
        "created_at_dt": created_at_dt,
        "estimated_cost": estimated_cost,
        "quantity_ordered": quantity_ordered,
        "purchase_order_id": purchase_order_id,
    }
    new_purchase_order_items = models.PurchaseOrderItems(**record_to_be_added)
    db.add(new_purchase_order_items)
    db.commit()
    db.refresh(new_purchase_order_items)
    purchase_order_items_inserted_record = new_purchase_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "purchase_order_items_inserted_record": purchase_order_items_inserted_record
        },
    }
    return res


async def put_purchase_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPurchaseOrderItemsId,
):
    id: str = raw_data.id
    purchase_order_id: Union[int, float] = raw_data.purchase_order_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    quantity_ordered: Union[int, float] = raw_data.quantity_ordered
    estimated_cost: float = raw_data.estimated_cost
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PurchaseOrderItems)
    query = query.filter(and_(models.PurchaseOrderItems.id == id))
    purchase_order_items_edited_record = query.first()

    if purchase_order_items_edited_record:
        for key, value in {
            "id": id,
            "medicine_id": medicine_id,
            "created_at_dt": created_at_dt,
            "estimated_cost": estimated_cost,
            "quantity_ordered": quantity_ordered,
            "purchase_order_id": purchase_order_id,
        }.items():
            setattr(purchase_order_items_edited_record, key, value)

        db.commit()

        db.refresh(purchase_order_items_edited_record)

        purchase_order_items_edited_record = (
            purchase_order_items_edited_record.to_dict()
            if hasattr(purchase_order_items_edited_record, "to_dict")
            else vars(purchase_order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "purchase_order_items_edited_record": purchase_order_items_edited_record
        },
    }
    return res


async def delete_purchase_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrderItems)
    query = query.filter(and_(models.PurchaseOrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        purchase_order_items_deleted = record_to_delete.to_dict()
    else:
        purchase_order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_order_items_deleted": purchase_order_items_deleted},
    }
    return res


async def delete_goods_received_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GoodsReceivedNotes)
    query = query.filter(and_(models.GoodsReceivedNotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        goods_received_notes_deleted = record_to_delete.to_dict()
    else:
        goods_received_notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"goods_received_notes_deleted": goods_received_notes_deleted},
    }
    return res


async def get_grn_items(
    request: Request,
    db: Session,
):

    query = db.query(models.GrnItems)

    grn_items_all = query.all()
    grn_items_all = (
        [new_data.to_dict() for new_data in grn_items_all]
        if grn_items_all
        else grn_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_all": grn_items_all},
    }
    return res


async def get_sale_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.SaleTransactions)

    sale_transactions_all = query.all()
    sale_transactions_all = (
        [new_data.to_dict() for new_data in sale_transactions_all]
        if sale_transactions_all
        else sale_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_transactions_all": sale_transactions_all},
    }
    return res


async def get_purchase_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.PurchaseOrders)

    purchase_orders_all = query.all()
    purchase_orders_all = (
        [new_data.to_dict() for new_data in purchase_orders_all]
        if purchase_orders_all
        else purchase_orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_all": purchase_orders_all},
    }
    return res


async def get_grn_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GrnItems)
    query = query.filter(and_(models.GrnItems.id == id))

    grn_items_one = query.first()

    grn_items_one = (
        (
            grn_items_one.to_dict()
            if hasattr(grn_items_one, "to_dict")
            else vars(grn_items_one)
        )
        if grn_items_one
        else grn_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_one": grn_items_one},
    }
    return res


async def put_sale_line_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSaleLineItemsId,
):
    id: str = raw_data.id
    sale_transaction_id: Union[int, float] = raw_data.sale_transaction_id
    batch_id: Union[int, float] = raw_data.batch_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount_amount: float = raw_data.discount_amount
    tax_rate_applied: float = raw_data.tax_rate_applied
    line_total: float = raw_data.line_total
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SaleLineItems)
    query = query.filter(and_(models.SaleLineItems.id == id))
    sale_line_items_edited_record = query.first()

    if sale_line_items_edited_record:
        for key, value in {
            "id": id,
            "batch_id": batch_id,
            "quantity": quantity,
            "line_total": line_total,
            "unit_price": unit_price,
            "medicine_id": medicine_id,
            "created_at_dt": created_at_dt,
            "discount_amount": discount_amount,
            "tax_rate_applied": tax_rate_applied,
            "sale_transaction_id": sale_transaction_id,
        }.items():
            setattr(sale_line_items_edited_record, key, value)

        db.commit()

        db.refresh(sale_line_items_edited_record)

        sale_line_items_edited_record = (
            sale_line_items_edited_record.to_dict()
            if hasattr(sale_line_items_edited_record, "to_dict")
            else vars(sale_line_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_line_items_edited_record": sale_line_items_edited_record},
    }
    return res


async def delete_sale_line_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SaleLineItems)
    query = query.filter(and_(models.SaleLineItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sale_line_items_deleted = record_to_delete.to_dict()
    else:
        sale_line_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_line_items_deleted": sale_line_items_deleted},
    }
    return res


async def get_sale_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SaleTransactions)
    query = query.filter(and_(models.SaleTransactions.id == id))

    sale_transactions_one = query.first()

    sale_transactions_one = (
        (
            sale_transactions_one.to_dict()
            if hasattr(sale_transactions_one, "to_dict")
            else vars(sale_transactions_one)
        )
        if sale_transactions_one
        else sale_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_transactions_one": sale_transactions_one},
    }
    return res


async def post_sale_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSaleTransactions,
):
    invoice_number: str = raw_data.invoice_number
    patient_id: Union[int, float] = raw_data.patient_id
    user_id: Union[int, float] = raw_data.user_id
    country_mode: str = raw_data.country_mode
    sale_datetime_dt: str = convert_to_datetime(raw_data.sale_datetime_dt)
    subtotal: float = raw_data.subtotal
    tax_amount: float = raw_data.tax_amount
    total_amount: float = raw_data.total_amount
    payment_method: str = raw_data.payment_method
    e_invoice_ref: str = raw_data.e_invoice_ref
    is_kiosk_sale: Union[int, float] = raw_data.is_kiosk_sale
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "subtotal": subtotal,
        "patient_id": patient_id,
        "tax_amount": tax_amount,
        "country_mode": country_mode,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "e_invoice_ref": e_invoice_ref,
        "is_kiosk_sale": is_kiosk_sale,
        "invoice_number": invoice_number,
        "payment_method": payment_method,
        "sale_datetime_dt": sale_datetime_dt,
    }
    new_sale_transactions = models.SaleTransactions(**record_to_be_added)
    db.add(new_sale_transactions)
    db.commit()
    db.refresh(new_sale_transactions)
    sale_transactions_inserted_record = new_sale_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "sale_transactions_inserted_record": sale_transactions_inserted_record
        },
    }
    return res


async def put_sale_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSaleTransactionsId,
):
    id: str = raw_data.id
    invoice_number: str = raw_data.invoice_number
    patient_id: Union[int, float] = raw_data.patient_id
    user_id: Union[int, float] = raw_data.user_id
    country_mode: str = raw_data.country_mode
    sale_datetime_dt: str = convert_to_datetime(raw_data.sale_datetime_dt)
    subtotal: float = raw_data.subtotal
    tax_amount: float = raw_data.tax_amount
    total_amount: float = raw_data.total_amount
    payment_method: str = raw_data.payment_method
    e_invoice_ref: str = raw_data.e_invoice_ref
    is_kiosk_sale: Union[int, float] = raw_data.is_kiosk_sale
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SaleTransactions)
    query = query.filter(and_(models.SaleTransactions.id == id))
    sale_transactions_edited_record = query.first()

    if sale_transactions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "subtotal": subtotal,
            "patient_id": patient_id,
            "tax_amount": tax_amount,
            "country_mode": country_mode,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "e_invoice_ref": e_invoice_ref,
            "is_kiosk_sale": is_kiosk_sale,
            "invoice_number": invoice_number,
            "payment_method": payment_method,
            "sale_datetime_dt": sale_datetime_dt,
        }.items():
            setattr(sale_transactions_edited_record, key, value)

        db.commit()

        db.refresh(sale_transactions_edited_record)

        sale_transactions_edited_record = (
            sale_transactions_edited_record.to_dict()
            if hasattr(sale_transactions_edited_record, "to_dict")
            else vars(sale_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_transactions_edited_record": sale_transactions_edited_record},
    }
    return res


async def delete_sale_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SaleTransactions)
    query = query.filter(and_(models.SaleTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sale_transactions_deleted = record_to_delete.to_dict()
    else:
        sale_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_transactions_deleted": sale_transactions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYWxtYW5wb3NodG9uQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjIzM2NjYjg4MWZkMzQ1MGZhZWNjNGU3NDZkODA3MTBkIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTQiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlNhbG1hblBvc2h0b24iLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODMwNTA3MDgsICJleHBpcnlfdGltZSI6IDE3ODMwNTA3MDh9JHvkEi4ASzps_VMm0Vn3hpGSPHHoIsLTogVjH5nKNRcyxF2j1lUiHUYNU8NfYGWjaODaH8ddv2-0xSIP0EboCA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f32f55bedaed40319fe04486d01ca9dd",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_grn_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostGrnItems,
):
    grn_id: Union[int, float] = raw_data.grn_id
    batch_id: Union[int, float] = raw_data.batch_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    quantity_received: Union[int, float] = raw_data.quantity_received
    cost_per_unit: float = raw_data.cost_per_unit
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "grn_id": grn_id,
        "batch_id": batch_id,
        "medicine_id": medicine_id,
        "cost_per_unit": cost_per_unit,
        "created_at_dt": created_at_dt,
        "expiry_date_dt": expiry_date_dt,
        "quantity_received": quantity_received,
    }
    new_grn_items = models.GrnItems(**record_to_be_added)
    db.add(new_grn_items)
    db.commit()
    db.refresh(new_grn_items)
    grn_items_inserted_record = new_grn_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_inserted_record": grn_items_inserted_record},
    }
    return res


async def put_grn_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGrnItemsId,
):
    id: str = raw_data.id
    grn_id: Union[int, float] = raw_data.grn_id
    batch_id: Union[int, float] = raw_data.batch_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    quantity_received: Union[int, float] = raw_data.quantity_received
    cost_per_unit: float = raw_data.cost_per_unit
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GrnItems)
    query = query.filter(and_(models.GrnItems.id == id))
    grn_items_edited_record = query.first()

    if grn_items_edited_record:
        for key, value in {
            "id": id,
            "grn_id": grn_id,
            "batch_id": batch_id,
            "medicine_id": medicine_id,
            "cost_per_unit": cost_per_unit,
            "created_at_dt": created_at_dt,
            "expiry_date_dt": expiry_date_dt,
            "quantity_received": quantity_received,
        }.items():
            setattr(grn_items_edited_record, key, value)

        db.commit()

        db.refresh(grn_items_edited_record)

        grn_items_edited_record = (
            grn_items_edited_record.to_dict()
            if hasattr(grn_items_edited_record, "to_dict")
            else vars(grn_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_edited_record": grn_items_edited_record},
    }
    return res


async def get_controlled_drug_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ControlledDrugLogs)

    controlled_drug_logs_all = query.all()
    controlled_drug_logs_all = (
        [new_data.to_dict() for new_data in controlled_drug_logs_all]
        if controlled_drug_logs_all
        else controlled_drug_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"controlled_drug_logs_all": controlled_drug_logs_all},
    }
    return res


async def delete_grn_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GrnItems)
    query = query.filter(and_(models.GrnItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        grn_items_deleted = record_to_delete.to_dict()
    else:
        grn_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_deleted": grn_items_deleted},
    }
    return res


async def get_controlled_drug_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ControlledDrugLogs)
    query = query.filter(and_(models.ControlledDrugLogs.id == id))

    controlled_drug_logs_one = query.first()

    controlled_drug_logs_one = (
        (
            controlled_drug_logs_one.to_dict()
            if hasattr(controlled_drug_logs_one, "to_dict")
            else vars(controlled_drug_logs_one)
        )
        if controlled_drug_logs_one
        else controlled_drug_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"controlled_drug_logs_one": controlled_drug_logs_one},
    }
    return res


async def get_purchase_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrders)
    query = query.filter(and_(models.PurchaseOrders.id == id))

    purchase_orders_one = query.first()

    purchase_orders_one = (
        (
            purchase_orders_one.to_dict()
            if hasattr(purchase_orders_one, "to_dict")
            else vars(purchase_orders_one)
        )
        if purchase_orders_one
        else purchase_orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_one": purchase_orders_one},
    }
    return res


async def post_purchase_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostPurchaseOrders,
):
    po_number: str = raw_data.po_number
    supplier_id: Union[int, float] = raw_data.supplier_id
    user_id: Union[int, float] = raw_data.user_id
    order_date_dt: str = convert_to_datetime(raw_data.order_date_dt)
    expected_delivery_date_dt: str = convert_to_datetime(
        raw_data.expected_delivery_date_dt
    )
    status: str = raw_data.status
    total_amount: float = raw_data.total_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "po_number": po_number,
        "supplier_id": supplier_id,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "order_date_dt": order_date_dt,
        "expected_delivery_date_dt": expected_delivery_date_dt,
    }
    new_purchase_orders = models.PurchaseOrders(**record_to_be_added)
    db.add(new_purchase_orders)
    db.commit()
    db.refresh(new_purchase_orders)
    purchase_orders_inserted_record = new_purchase_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_inserted_record": purchase_orders_inserted_record},
    }
    return res


async def put_purchase_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPurchaseOrdersId,
):
    id: str = raw_data.id
    po_number: str = raw_data.po_number
    supplier_id: Union[int, float] = raw_data.supplier_id
    user_id: Union[int, float] = raw_data.user_id
    order_date_dt: str = convert_to_datetime(raw_data.order_date_dt)
    expected_delivery_date_dt: str = convert_to_datetime(
        raw_data.expected_delivery_date_dt
    )
    status: str = raw_data.status
    total_amount: float = raw_data.total_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PurchaseOrders)
    query = query.filter(and_(models.PurchaseOrders.id == id))
    purchase_orders_edited_record = query.first()

    if purchase_orders_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "po_number": po_number,
            "supplier_id": supplier_id,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "order_date_dt": order_date_dt,
            "expected_delivery_date_dt": expected_delivery_date_dt,
        }.items():
            setattr(purchase_orders_edited_record, key, value)

        db.commit()

        db.refresh(purchase_orders_edited_record)

        purchase_orders_edited_record = (
            purchase_orders_edited_record.to_dict()
            if hasattr(purchase_orders_edited_record, "to_dict")
            else vars(purchase_orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_edited_record": purchase_orders_edited_record},
    }
    return res


async def delete_purchase_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrders)
    query = query.filter(and_(models.PurchaseOrders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        purchase_orders_deleted = record_to_delete.to_dict()
    else:
        purchase_orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_deleted": purchase_orders_deleted},
    }
    return res


async def post_controlled_drug_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostControlledDrugLogs,
):
    sale_transaction_id: Union[int, float] = raw_data.sale_transaction_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    patient_id: Union[int, float] = raw_data.patient_id
    id_scan_url: str = raw_data.id_scan_url
    prescription_scan_url: str = raw_data.prescription_scan_url
    patient_photo_url: str = raw_data.patient_photo_url
    dispensed_by_user_id: Union[int, float] = raw_data.dispensed_by_user_id
    dispensed_at_dt: str = convert_to_datetime(raw_data.dispensed_at_dt)
    country_form_type: str = raw_data.country_form_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "patient_id": patient_id,
        "id_scan_url": id_scan_url,
        "medicine_id": medicine_id,
        "created_at_dt": created_at_dt,
        "dispensed_at_dt": dispensed_at_dt,
        "country_form_type": country_form_type,
        "patient_photo_url": patient_photo_url,
        "sale_transaction_id": sale_transaction_id,
        "dispensed_by_user_id": dispensed_by_user_id,
        "prescription_scan_url": prescription_scan_url,
    }
    new_controlled_drug_logs = models.ControlledDrugLogs(**record_to_be_added)
    db.add(new_controlled_drug_logs)
    db.commit()
    db.refresh(new_controlled_drug_logs)
    controlled_drug_logs_inserted_record = new_controlled_drug_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "controlled_drug_logs_inserted_record": controlled_drug_logs_inserted_record
        },
    }
    return res


async def put_controlled_drug_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutControlledDrugLogsId,
):
    id: str = raw_data.id
    sale_transaction_id: Union[int, float] = raw_data.sale_transaction_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    patient_id: Union[int, float] = raw_data.patient_id
    id_scan_url: str = raw_data.id_scan_url
    prescription_scan_url: str = raw_data.prescription_scan_url
    patient_photo_url: str = raw_data.patient_photo_url
    dispensed_by_user_id: Union[int, float] = raw_data.dispensed_by_user_id
    dispensed_at_dt: str = convert_to_datetime(raw_data.dispensed_at_dt)
    country_form_type: str = raw_data.country_form_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ControlledDrugLogs)
    query = query.filter(and_(models.ControlledDrugLogs.id == id))
    controlled_drug_logs_edited_record = query.first()

    if controlled_drug_logs_edited_record:
        for key, value in {
            "id": id,
            "patient_id": patient_id,
            "id_scan_url": id_scan_url,
            "medicine_id": medicine_id,
            "created_at_dt": created_at_dt,
            "dispensed_at_dt": dispensed_at_dt,
            "country_form_type": country_form_type,
            "patient_photo_url": patient_photo_url,
            "sale_transaction_id": sale_transaction_id,
            "dispensed_by_user_id": dispensed_by_user_id,
            "prescription_scan_url": prescription_scan_url,
        }.items():
            setattr(controlled_drug_logs_edited_record, key, value)

        db.commit()

        db.refresh(controlled_drug_logs_edited_record)

        controlled_drug_logs_edited_record = (
            controlled_drug_logs_edited_record.to_dict()
            if hasattr(controlled_drug_logs_edited_record, "to_dict")
            else vars(controlled_drug_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "controlled_drug_logs_edited_record": controlled_drug_logs_edited_record
        },
    }
    return res


async def delete_controlled_drug_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ControlledDrugLogs)
    query = query.filter(and_(models.ControlledDrugLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        controlled_drug_logs_deleted = record_to_delete.to_dict()
    else:
        controlled_drug_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"controlled_drug_logs_deleted": controlled_drug_logs_deleted},
    }
    return res


async def get_stock_adjustments(
    request: Request,
    db: Session,
):

    query = db.query(models.StockAdjustments)

    stock_adjustments_all = query.all()
    stock_adjustments_all = (
        [new_data.to_dict() for new_data in stock_adjustments_all]
        if stock_adjustments_all
        else stock_adjustments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_adjustments_all": stock_adjustments_all},
    }
    return res


async def get_batches(
    request: Request,
    db: Session,
):

    query = db.query(models.Batches)

    batches_all = query.all()
    batches_all = (
        [new_data.to_dict() for new_data in batches_all] if batches_all else batches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batches_all": batches_all},
    }
    return res


async def get_stock_adjustments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockAdjustments)
    query = query.filter(and_(models.StockAdjustments.id == id))

    stock_adjustments_one = query.first()

    stock_adjustments_one = (
        (
            stock_adjustments_one.to_dict()
            if hasattr(stock_adjustments_one, "to_dict")
            else vars(stock_adjustments_one)
        )
        if stock_adjustments_one
        else stock_adjustments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_adjustments_one": stock_adjustments_one},
    }
    return res


async def post_stock_adjustments(
    request: Request,
    db: Session,
    raw_data: schemas.PostStockAdjustments,
):
    batch_id: Union[int, float] = raw_data.batch_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    adjustment_type: str = raw_data.adjustment_type
    quantity_change: Union[int, float] = raw_data.quantity_change
    reason: str = raw_data.reason
    adjusted_by_user_id: Union[int, float] = raw_data.adjusted_by_user_id
    adjustment_date_dt: str = convert_to_datetime(raw_data.adjustment_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "reason": reason,
        "batch_id": batch_id,
        "medicine_id": medicine_id,
        "created_at_dt": created_at_dt,
        "adjustment_type": adjustment_type,
        "quantity_change": quantity_change,
        "adjustment_date_dt": adjustment_date_dt,
        "adjusted_by_user_id": adjusted_by_user_id,
    }
    new_stock_adjustments = models.StockAdjustments(**record_to_be_added)
    db.add(new_stock_adjustments)
    db.commit()
    db.refresh(new_stock_adjustments)
    stock_adjustments_inserted_record = new_stock_adjustments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stock_adjustments_inserted_record": stock_adjustments_inserted_record
        },
    }
    return res


async def get_medicines(
    request: Request,
    db: Session,
):

    query = db.query(models.Medicines)

    medicines_all = query.all()
    medicines_all = (
        [new_data.to_dict() for new_data in medicines_all]
        if medicines_all
        else medicines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_all": medicines_all},
    }
    return res


async def put_stock_adjustments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStockAdjustmentsId,
):
    id: str = raw_data.id
    batch_id: Union[int, float] = raw_data.batch_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    adjustment_type: str = raw_data.adjustment_type
    quantity_change: Union[int, float] = raw_data.quantity_change
    reason: str = raw_data.reason
    adjusted_by_user_id: Union[int, float] = raw_data.adjusted_by_user_id
    adjustment_date_dt: str = convert_to_datetime(raw_data.adjustment_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StockAdjustments)
    query = query.filter(and_(models.StockAdjustments.id == id))
    stock_adjustments_edited_record = query.first()

    if stock_adjustments_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "batch_id": batch_id,
            "medicine_id": medicine_id,
            "created_at_dt": created_at_dt,
            "adjustment_type": adjustment_type,
            "quantity_change": quantity_change,
            "adjustment_date_dt": adjustment_date_dt,
            "adjusted_by_user_id": adjusted_by_user_id,
        }.items():
            setattr(stock_adjustments_edited_record, key, value)

        db.commit()

        db.refresh(stock_adjustments_edited_record)

        stock_adjustments_edited_record = (
            stock_adjustments_edited_record.to_dict()
            if hasattr(stock_adjustments_edited_record, "to_dict")
            else vars(stock_adjustments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_adjustments_edited_record": stock_adjustments_edited_record},
    }
    return res


async def get_batches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Batches)
    query = query.filter(and_(models.Batches.id == id))

    batches_one = query.first()

    batches_one = (
        (
            batches_one.to_dict()
            if hasattr(batches_one, "to_dict")
            else vars(batches_one)
        )
        if batches_one
        else batches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batches_one": batches_one},
    }
    return res


async def delete_stock_adjustments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockAdjustments)
    query = query.filter(and_(models.StockAdjustments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stock_adjustments_deleted = record_to_delete.to_dict()
    else:
        stock_adjustments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_adjustments_deleted": stock_adjustments_deleted},
    }
    return res


async def get_medicines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Medicines)
    query = query.filter(and_(models.Medicines.id == id))

    medicines_one = query.first()

    medicines_one = (
        (
            medicines_one.to_dict()
            if hasattr(medicines_one, "to_dict")
            else vars(medicines_one)
        )
        if medicines_one
        else medicines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_one": medicines_one},
    }
    return res


async def post_medicines(
    request: Request,
    db: Session,
    raw_data: schemas.PostMedicines,
):
    name: str = raw_data.name
    generic_name: str = raw_data.generic_name
    barcode: str = raw_data.barcode
    rfid_tag: str = raw_data.rfid_tag
    category: str = raw_data.category
    manufacturer: str = raw_data.manufacturer
    mrp: float = raw_data.mrp
    tax_category_id: Union[int, float] = raw_data.tax_category_id
    is_controlled: Union[int, float] = raw_data.is_controlled
    reorder_level: Union[int, float] = raw_data.reorder_level
    lead_time_days: Union[int, float] = raw_data.lead_time_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "mrp": mrp,
        "name": name,
        "barcode": barcode,
        "category": category,
        "rfid_tag": rfid_tag,
        "generic_name": generic_name,
        "manufacturer": manufacturer,
        "created_at_dt": created_at_dt,
        "is_controlled": is_controlled,
        "reorder_level": reorder_level,
        "updated_at_dt": updated_at_dt,
        "lead_time_days": lead_time_days,
        "tax_category_id": tax_category_id,
    }
    new_medicines = models.Medicines(**record_to_be_added)
    db.add(new_medicines)
    db.commit()
    db.refresh(new_medicines)
    medicines_inserted_record = new_medicines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_inserted_record": medicines_inserted_record},
    }
    return res


async def put_medicines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMedicinesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    generic_name: str = raw_data.generic_name
    barcode: str = raw_data.barcode
    rfid_tag: str = raw_data.rfid_tag
    category: str = raw_data.category
    manufacturer: str = raw_data.manufacturer
    mrp: float = raw_data.mrp
    tax_category_id: Union[int, float] = raw_data.tax_category_id
    is_controlled: Union[int, float] = raw_data.is_controlled
    reorder_level: Union[int, float] = raw_data.reorder_level
    lead_time_days: Union[int, float] = raw_data.lead_time_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Medicines)
    query = query.filter(and_(models.Medicines.id == id))
    medicines_edited_record = query.first()

    if medicines_edited_record:
        for key, value in {
            "id": id,
            "mrp": mrp,
            "name": name,
            "barcode": barcode,
            "category": category,
            "rfid_tag": rfid_tag,
            "generic_name": generic_name,
            "manufacturer": manufacturer,
            "created_at_dt": created_at_dt,
            "is_controlled": is_controlled,
            "reorder_level": reorder_level,
            "updated_at_dt": updated_at_dt,
            "lead_time_days": lead_time_days,
            "tax_category_id": tax_category_id,
        }.items():
            setattr(medicines_edited_record, key, value)

        db.commit()

        db.refresh(medicines_edited_record)

        medicines_edited_record = (
            medicines_edited_record.to_dict()
            if hasattr(medicines_edited_record, "to_dict")
            else vars(medicines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_edited_record": medicines_edited_record},
    }
    return res


async def delete_medicines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Medicines)
    query = query.filter(and_(models.Medicines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        medicines_deleted = record_to_delete.to_dict()
    else:
        medicines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_deleted": medicines_deleted},
    }
    return res


async def post_batches(
    request: Request,
    db: Session,
    raw_data: schemas.PostBatches,
):
    medicine_id: Union[int, float] = raw_data.medicine_id
    batch_number: str = raw_data.batch_number
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    quantity_on_hand: Union[int, float] = raw_data.quantity_on_hand
    purchase_price: float = raw_data.purchase_price
    supplier_id: Union[int, float] = raw_data.supplier_id
    received_date_dt: str = convert_to_datetime(raw_data.received_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "medicine_id": medicine_id,
        "supplier_id": supplier_id,
        "batch_number": batch_number,
        "created_at_dt": created_at_dt,
        "expiry_date_dt": expiry_date_dt,
        "purchase_price": purchase_price,
        "quantity_on_hand": quantity_on_hand,
        "received_date_dt": received_date_dt,
    }
    new_batches = models.Batches(**record_to_be_added)
    db.add(new_batches)
    db.commit()
    db.refresh(new_batches)
    batches_inserted_record = new_batches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batches_inserted_record": batches_inserted_record},
    }
    return res


async def put_batches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBatchesId,
):
    id: str = raw_data.id
    medicine_id: Union[int, float] = raw_data.medicine_id
    batch_number: str = raw_data.batch_number
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    quantity_on_hand: Union[int, float] = raw_data.quantity_on_hand
    purchase_price: float = raw_data.purchase_price
    supplier_id: Union[int, float] = raw_data.supplier_id
    received_date_dt: str = convert_to_datetime(raw_data.received_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Batches)
    query = query.filter(and_(models.Batches.id == id))
    batches_edited_record = query.first()

    if batches_edited_record:
        for key, value in {
            "id": id,
            "medicine_id": medicine_id,
            "supplier_id": supplier_id,
            "batch_number": batch_number,
            "created_at_dt": created_at_dt,
            "expiry_date_dt": expiry_date_dt,
            "purchase_price": purchase_price,
            "quantity_on_hand": quantity_on_hand,
            "received_date_dt": received_date_dt,
        }.items():
            setattr(batches_edited_record, key, value)

        db.commit()

        db.refresh(batches_edited_record)

        batches_edited_record = (
            batches_edited_record.to_dict()
            if hasattr(batches_edited_record, "to_dict")
            else vars(batches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batches_edited_record": batches_edited_record},
    }
    return res


async def delete_batches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Batches)
    query = query.filter(and_(models.Batches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        batches_deleted = record_to_delete.to_dict()
    else:
        batches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batches_deleted": batches_deleted},
    }
    return res


async def get_suppliers(
    request: Request,
    db: Session,
):

    query = db.query(models.Suppliers)

    suppliers_all = query.all()
    suppliers_all = (
        [new_data.to_dict() for new_data in suppliers_all]
        if suppliers_all
        else suppliers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_all": suppliers_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_suppliers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))

    suppliers_one = query.first()

    suppliers_one = (
        (
            suppliers_one.to_dict()
            if hasattr(suppliers_one, "to_dict")
            else vars(suppliers_one)
        )
        if suppliers_one
        else suppliers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_one": suppliers_one},
    }
    return res


async def post_suppliers(
    request: Request,
    db: Session,
    raw_data: schemas.PostSuppliers,
):
    name: str = raw_data.name
    contact_person: str = raw_data.contact_person
    phone: str = raw_data.phone
    email: str = raw_data.email
    address: str = raw_data.address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "email": email,
        "phone": phone,
        "address": address,
        "created_at_dt": created_at_dt,
        "contact_person": contact_person,
    }
    new_suppliers = models.Suppliers(**record_to_be_added)
    db.add(new_suppliers)
    db.commit()
    db.refresh(new_suppliers)
    suppliers_inserted_record = new_suppliers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_inserted_record": suppliers_inserted_record},
    }
    return res


async def put_suppliers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSuppliersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    contact_person: str = raw_data.contact_person
    phone: str = raw_data.phone
    email: str = raw_data.email
    address: str = raw_data.address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))
    suppliers_edited_record = query.first()

    if suppliers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "email": email,
            "phone": phone,
            "address": address,
            "created_at_dt": created_at_dt,
            "contact_person": contact_person,
        }.items():
            setattr(suppliers_edited_record, key, value)

        db.commit()

        db.refresh(suppliers_edited_record)

        suppliers_edited_record = (
            suppliers_edited_record.to_dict()
            if hasattr(suppliers_edited_record, "to_dict")
            else vars(suppliers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_edited_record": suppliers_edited_record},
    }
    return res


async def delete_suppliers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        suppliers_deleted = record_to_delete.to_dict()
    else:
        suppliers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_deleted": suppliers_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """K48L5ZecMWjAJ8xYfOPJ_hNGi2cPF2mP49apV74sUNs="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """K48L5ZecMWjAJ8xYfOPJ_hNGi2cPF2mP49apV74sUNs=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
