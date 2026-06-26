from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Batches(BaseModel):
    medicine_id: Optional[Union[int, float]]=None
    batch_number: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    quantity_on_hand: Optional[Union[int, float]]=None
    purchase_price: Optional[float]=None
    supplier_id: Optional[Union[int, float]]=None
    received_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadBatches(BaseModel):
    medicine_id: Optional[Union[int, float]]=None
    batch_number: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    quantity_on_hand: Optional[Union[int, float]]=None
    purchase_price: Optional[float]=None
    supplier_id: Optional[Union[int, float]]=None
    received_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ControlledDrugLogs(BaseModel):
    sale_transaction_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    patient_id: Optional[Union[int, float]]=None
    id_scan_url: Optional[str]=None
    prescription_scan_url: Optional[str]=None
    patient_photo_url: Optional[str]=None
    dispensed_by_user_id: Optional[Union[int, float]]=None
    dispensed_at_dt: Optional[Any]=None
    country_form_type: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadControlledDrugLogs(BaseModel):
    sale_transaction_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    patient_id: Optional[Union[int, float]]=None
    id_scan_url: Optional[str]=None
    prescription_scan_url: Optional[str]=None
    patient_photo_url: Optional[str]=None
    dispensed_by_user_id: Optional[Union[int, float]]=None
    dispensed_at_dt: Optional[Any]=None
    country_form_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DrugInteractionRules(BaseModel):
    medicine_a_id: Optional[Union[int, float]]=None
    medicine_b_id: Optional[Union[int, float]]=None
    severity: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadDrugInteractionRules(BaseModel):
    medicine_a_id: Optional[Union[int, float]]=None
    medicine_b_id: Optional[Union[int, float]]=None
    severity: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GoodsReceivedNotes(BaseModel):
    grn_number: str
    purchase_order_id: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    received_date_dt: Optional[Any]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadGoodsReceivedNotes(BaseModel):
    grn_number: str
    purchase_order_id: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    received_date_dt: Optional[Any]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GrnItems(BaseModel):
    grn_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity_received: Optional[Union[int, float]]=None
    cost_per_unit: Optional[float]=None
    expiry_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadGrnItems(BaseModel):
    grn_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity_received: Optional[Union[int, float]]=None
    cost_per_unit: Optional[float]=None
    expiry_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Medicines(BaseModel):
    name: str
    generic_name: Optional[str]=None
    barcode: Optional[str]=None
    rfid_tag: Optional[str]=None
    category: Optional[str]=None
    manufacturer: Optional[str]=None
    mrp: Optional[float]=None
    tax_category_id: Optional[Union[int, float]]=None
    is_controlled: Optional[Union[int, float]]=None
    reorder_level: Optional[Union[int, float]]=None
    lead_time_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMedicines(BaseModel):
    name: str
    generic_name: Optional[str]=None
    barcode: Optional[str]=None
    rfid_tag: Optional[str]=None
    category: Optional[str]=None
    manufacturer: Optional[str]=None
    mrp: Optional[float]=None
    tax_category_id: Optional[Union[int, float]]=None
    is_controlled: Optional[Union[int, float]]=None
    reorder_level: Optional[Union[int, float]]=None
    lead_time_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Patients(BaseModel):
    name: str
    birth_date_dt: Optional[Any]=None
    weight_kg: Optional[float]=None
    id_document_number: Optional[str]=None
    id_type: Optional[str]=None
    allergies: Optional[str]=None
    chronic_conditions: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPatients(BaseModel):
    name: str
    birth_date_dt: Optional[Any]=None
    weight_kg: Optional[float]=None
    id_document_number: Optional[str]=None
    id_type: Optional[str]=None
    allergies: Optional[str]=None
    chronic_conditions: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PurchaseOrderItems(BaseModel):
    purchase_order_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity_ordered: Optional[Union[int, float]]=None
    estimated_cost: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadPurchaseOrderItems(BaseModel):
    purchase_order_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity_ordered: Optional[Union[int, float]]=None
    estimated_cost: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PurchaseOrders(BaseModel):
    po_number: str
    supplier_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    order_date_dt: Optional[Any]=None
    expected_delivery_date_dt: Optional[Any]=None
    status: Optional[str]=None
    total_amount: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadPurchaseOrders(BaseModel):
    po_number: str
    supplier_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    order_date_dt: Optional[Any]=None
    expected_delivery_date_dt: Optional[Any]=None
    status: Optional[str]=None
    total_amount: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SaleLineItems(BaseModel):
    sale_transaction_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[float]=None
    discount_amount: Optional[float]=None
    tax_rate_applied: Optional[float]=None
    line_total: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadSaleLineItems(BaseModel):
    sale_transaction_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[float]=None
    discount_amount: Optional[float]=None
    tax_rate_applied: Optional[float]=None
    line_total: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SaleTransactions(BaseModel):
    invoice_number: str
    patient_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    country_mode: Optional[str]=None
    sale_datetime_dt: Optional[Any]=None
    subtotal: Optional[float]=None
    tax_amount: Optional[float]=None
    total_amount: Optional[float]=None
    payment_method: Optional[str]=None
    e_invoice_ref: Optional[str]=None
    is_kiosk_sale: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSaleTransactions(BaseModel):
    invoice_number: str
    patient_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    country_mode: Optional[str]=None
    sale_datetime_dt: Optional[Any]=None
    subtotal: Optional[float]=None
    tax_amount: Optional[float]=None
    total_amount: Optional[float]=None
    payment_method: Optional[str]=None
    e_invoice_ref: Optional[str]=None
    is_kiosk_sale: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StockAdjustments(BaseModel):
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    adjustment_type: Optional[str]=None
    quantity_change: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    adjusted_by_user_id: Optional[Union[int, float]]=None
    adjustment_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadStockAdjustments(BaseModel):
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    adjustment_type: Optional[str]=None
    quantity_change: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    adjusted_by_user_id: Optional[Union[int, float]]=None
    adjustment_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Suppliers(BaseModel):
    name: str
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSuppliers(BaseModel):
    name: str
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TaxCategories(BaseModel):
    name: str
    rate_pk: Optional[float]=None
    rate_ae: Optional[float]=None
    rate_uk: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadTaxCategories(BaseModel):
    name: str
    rate_pk: Optional[float]=None
    rate_ae: Optional[float]=None
    rate_uk: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostDrugInteractionRules(BaseModel):
    medicine_a_id: Optional[Union[int, float]]=None
    medicine_b_id: Optional[Union[int, float]]=None
    severity: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDrugInteractionRulesId(BaseModel):
    id: str = Field(..., max_length=100)
    medicine_a_id: Optional[Union[int, float]]=None
    medicine_b_id: Optional[Union[int, float]]=None
    severity: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPatients(BaseModel):
    name: str = Field(..., max_length=255)
    birth_date_dt: Optional[str]=None
    weight_kg: Optional[Any]=None
    id_document_number: Optional[str]=None
    id_type: Optional[str]=None
    allergies: Optional[str]=None
    chronic_conditions: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPatientsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    birth_date_dt: Optional[str]=None
    weight_kg: Optional[Any]=None
    id_document_number: Optional[str]=None
    id_type: Optional[str]=None
    allergies: Optional[str]=None
    chronic_conditions: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostGoodsReceivedNotes(BaseModel):
    grn_number: str = Field(..., max_length=255)
    purchase_order_id: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    received_date_dt: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGoodsReceivedNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    grn_number: str = Field(..., max_length=255)
    purchase_order_id: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    received_date_dt: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSaleLineItems(BaseModel):
    sale_transaction_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[Any]=None
    discount_amount: Optional[Any]=None
    tax_rate_applied: Optional[Any]=None
    line_total: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTaxCategories(BaseModel):
    name: str = Field(..., max_length=50)
    rate_pk: Optional[Any]=None
    rate_ae: Optional[Any]=None
    rate_uk: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTaxCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    rate_pk: Optional[Any]=None
    rate_ae: Optional[Any]=None
    rate_uk: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPurchaseOrderItems(BaseModel):
    purchase_order_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity_ordered: Optional[Union[int, float]]=None
    estimated_cost: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPurchaseOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    purchase_order_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity_ordered: Optional[Union[int, float]]=None
    estimated_cost: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSaleLineItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    sale_transaction_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[Any]=None
    discount_amount: Optional[Any]=None
    tax_rate_applied: Optional[Any]=None
    line_total: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSaleTransactions(BaseModel):
    invoice_number: str = Field(..., max_length=255)
    patient_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    country_mode: Optional[str]=None
    sale_datetime_dt: Optional[str]=None
    subtotal: Optional[Any]=None
    tax_amount: Optional[Any]=None
    total_amount: Optional[Any]=None
    payment_method: Optional[str]=None
    e_invoice_ref: Optional[str]=None
    is_kiosk_sale: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSaleTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    invoice_number: str = Field(..., max_length=255)
    patient_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    country_mode: Optional[str]=None
    sale_datetime_dt: Optional[str]=None
    subtotal: Optional[Any]=None
    tax_amount: Optional[Any]=None
    total_amount: Optional[Any]=None
    payment_method: Optional[str]=None
    e_invoice_ref: Optional[str]=None
    is_kiosk_sale: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGrnItems(BaseModel):
    grn_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity_received: Optional[Union[int, float]]=None
    cost_per_unit: Optional[Any]=None
    expiry_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGrnItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    grn_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    quantity_received: Optional[Union[int, float]]=None
    cost_per_unit: Optional[Any]=None
    expiry_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPurchaseOrders(BaseModel):
    po_number: str = Field(..., max_length=255)
    supplier_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    order_date_dt: Optional[str]=None
    expected_delivery_date_dt: Optional[str]=None
    status: Optional[str]=None
    total_amount: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPurchaseOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    po_number: str = Field(..., max_length=255)
    supplier_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    order_date_dt: Optional[str]=None
    expected_delivery_date_dt: Optional[str]=None
    status: Optional[str]=None
    total_amount: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostControlledDrugLogs(BaseModel):
    sale_transaction_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    patient_id: Optional[Union[int, float]]=None
    id_scan_url: Optional[str]=None
    prescription_scan_url: Optional[str]=None
    patient_photo_url: Optional[str]=None
    dispensed_by_user_id: Optional[Union[int, float]]=None
    dispensed_at_dt: Optional[str]=None
    country_form_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutControlledDrugLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    sale_transaction_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    patient_id: Optional[Union[int, float]]=None
    id_scan_url: Optional[str]=None
    prescription_scan_url: Optional[str]=None
    patient_photo_url: Optional[str]=None
    dispensed_by_user_id: Optional[Union[int, float]]=None
    dispensed_at_dt: Optional[str]=None
    country_form_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStockAdjustments(BaseModel):
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    adjustment_type: Optional[str]=None
    quantity_change: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    adjusted_by_user_id: Optional[Union[int, float]]=None
    adjustment_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStockAdjustmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    batch_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    adjustment_type: Optional[str]=None
    quantity_change: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    adjusted_by_user_id: Optional[Union[int, float]]=None
    adjustment_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMedicines(BaseModel):
    name: str = Field(..., max_length=255)
    generic_name: Optional[str]=None
    barcode: Optional[str]=None
    rfid_tag: Optional[str]=None
    category: Optional[str]=None
    manufacturer: Optional[str]=None
    mrp: Optional[Any]=None
    tax_category_id: Optional[Union[int, float]]=None
    is_controlled: Optional[Union[int, float]]=None
    reorder_level: Optional[Union[int, float]]=None
    lead_time_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMedicinesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    generic_name: Optional[str]=None
    barcode: Optional[str]=None
    rfid_tag: Optional[str]=None
    category: Optional[str]=None
    manufacturer: Optional[str]=None
    mrp: Optional[Any]=None
    tax_category_id: Optional[Union[int, float]]=None
    is_controlled: Optional[Union[int, float]]=None
    reorder_level: Optional[Union[int, float]]=None
    lead_time_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBatches(BaseModel):
    medicine_id: Optional[Union[int, float]]=None
    batch_number: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    quantity_on_hand: Optional[Union[int, float]]=None
    purchase_price: Optional[Any]=None
    supplier_id: Optional[Union[int, float]]=None
    received_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBatchesId(BaseModel):
    id: str = Field(..., max_length=100)
    medicine_id: Optional[Union[int, float]]=None
    batch_number: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    quantity_on_hand: Optional[Union[int, float]]=None
    purchase_price: Optional[Any]=None
    supplier_id: Optional[Union[int, float]]=None
    received_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSuppliers(BaseModel):
    name: str = Field(..., max_length=255)
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSuppliersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDrugInteractionRulesIdQueryParams(BaseModel):
    """Query parameter validation for get_drug_interaction_rules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDrugInteractionRulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_drug_interaction_rules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSaleLineItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_sale_line_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPatientsIdQueryParams(BaseModel):
    """Query parameter validation for get_patients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePatientsIdQueryParams(BaseModel):
    """Query parameter validation for delete_patients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGoodsReceivedNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_goods_received_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTaxCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_tax_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTaxCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_tax_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPurchaseOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_purchase_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePurchaseOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_purchase_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGoodsReceivedNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_goods_received_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGrnItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_grn_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSaleLineItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sale_line_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSaleTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sale_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSaleTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sale_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGrnItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_grn_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetControlledDrugLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_controlled_drug_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPurchaseOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_purchase_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePurchaseOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_purchase_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteControlledDrugLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_controlled_drug_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStockAdjustmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_stock_adjustments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBatchesIdQueryParams(BaseModel):
    """Query parameter validation for get_batches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStockAdjustmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stock_adjustments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMedicinesIdQueryParams(BaseModel):
    """Query parameter validation for get_medicines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMedicinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_medicines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBatchesIdQueryParams(BaseModel):
    """Query parameter validation for delete_batches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSuppliersIdQueryParams(BaseModel):
    """Query parameter validation for get_suppliers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSuppliersIdQueryParams(BaseModel):
    """Query parameter validation for delete_suppliers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
