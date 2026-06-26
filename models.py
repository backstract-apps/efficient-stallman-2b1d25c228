from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Batches(Base):
    __tablename__ = "batches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    medicine_id = Column(Integer, nullable=True)
    batch_number = Column(String, nullable=True)
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    quantity_on_hand = Column(Integer, nullable=True)
    purchase_price = Column(Float, nullable=True)
    supplier_id = Column(Integer, nullable=True)
    received_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ControlledDrugLogs(Base):
    __tablename__ = "controlled_drug_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sale_transaction_id = Column(Integer, nullable=True)
    medicine_id = Column(Integer, nullable=True)
    patient_id = Column(Integer, nullable=True)
    id_scan_url = Column(String, nullable=True)
    prescription_scan_url = Column(String, nullable=True)
    patient_photo_url = Column(String, nullable=True)
    dispensed_by_user_id = Column(Integer, nullable=True)
    dispensed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    country_form_type = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DrugInteractionRules(Base):
    __tablename__ = "drug_interaction_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    medicine_a_id = Column(Integer, nullable=True)
    medicine_b_id = Column(Integer, nullable=True)
    severity = Column(String, nullable=True)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GoodsReceivedNotes(Base):
    __tablename__ = "goods_received_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    grn_number = Column(String)
    purchase_order_id = Column(Integer, nullable=True)
    supplier_id = Column(Integer, nullable=True)
    received_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GrnItems(Base):
    __tablename__ = "grn_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    grn_id = Column(Integer, nullable=True)
    batch_id = Column(Integer, nullable=True)
    medicine_id = Column(Integer, nullable=True)
    quantity_received = Column(Integer, nullable=True)
    cost_per_unit = Column(Float, nullable=True)
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Medicines(Base):
    __tablename__ = "medicines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    generic_name = Column(String, nullable=True)
    barcode = Column(String, nullable=True)
    rfid_tag = Column(String, nullable=True)
    category = Column(String, nullable=True)
    manufacturer = Column(String, nullable=True)
    mrp = Column(Float, nullable=True)
    tax_category_id = Column(Integer, nullable=True)
    is_controlled = Column(Integer, nullable=True)
    reorder_level = Column(Integer, nullable=True)
    lead_time_days = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Patients(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    birth_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    weight_kg = Column(Float, nullable=True)
    id_document_number = Column(String, nullable=True)
    id_type = Column(String, nullable=True)
    allergies = Column(String, nullable=True)
    chronic_conditions = Column(String, nullable=True)
    loyalty_points = Column(Integer, nullable=True)
    photo_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PurchaseOrderItems(Base):
    __tablename__ = "purchase_order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    purchase_order_id = Column(Integer, nullable=True)
    medicine_id = Column(Integer, nullable=True)
    quantity_ordered = Column(Integer, nullable=True)
    estimated_cost = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PurchaseOrders(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    po_number = Column(String)
    supplier_id = Column(Integer, nullable=True)
    user_id = Column(Integer, nullable=True)
    order_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    expected_delivery_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    status = Column(String, nullable=True)
    total_amount = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SaleLineItems(Base):
    __tablename__ = "sale_line_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sale_transaction_id = Column(Integer, nullable=True)
    batch_id = Column(Integer, nullable=True)
    medicine_id = Column(Integer, nullable=True)
    quantity = Column(Integer, nullable=True)
    unit_price = Column(Float, nullable=True)
    discount_amount = Column(Float, nullable=True)
    tax_rate_applied = Column(Float, nullable=True)
    line_total = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SaleTransactions(Base):
    __tablename__ = "sale_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_number = Column(String)
    patient_id = Column(Integer, nullable=True)
    user_id = Column(Integer, nullable=True)
    country_mode = Column(String, nullable=True)
    sale_datetime_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    subtotal = Column(Float, nullable=True)
    tax_amount = Column(Float, nullable=True)
    total_amount = Column(Float, nullable=True)
    payment_method = Column(String, nullable=True)
    e_invoice_ref = Column(String, nullable=True)
    is_kiosk_sale = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StockAdjustments(Base):
    __tablename__ = "stock_adjustments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    batch_id = Column(Integer, nullable=True)
    medicine_id = Column(Integer, nullable=True)
    adjustment_type = Column(String, nullable=True)
    quantity_change = Column(Integer, nullable=True)
    reason = Column(String, nullable=True)
    adjusted_by_user_id = Column(Integer, nullable=True)
    adjustment_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Suppliers(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    contact_person = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    address = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TaxCategories(Base):
    __tablename__ = "tax_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    rate_pk = Column(Float, nullable=True)
    rate_ae = Column(Float, nullable=True)
    rate_uk = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


