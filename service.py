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


async def get_hero_banners(
    request: Request,
    db: Session,
):

    query = db.query(models.HeroBanners)

    hero_banners_all = query.all()
    hero_banners_all = (
        [new_data.to_dict() for new_data in hero_banners_all]
        if hero_banners_all
        else hero_banners_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_banners_all": hero_banners_all},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_coupons(
    request: Request,
    db: Session,
    raw_data: schemas.PostCoupons,
):
    code: str = raw_data.code
    description: str = raw_data.description
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    min_order_amount: float = raw_data.min_order_amount
    max_discount_amount: float = raw_data.max_discount_amount
    usage_limit: Union[int, float] = raw_data.usage_limit
    used_count: Union[int, float] = raw_data.used_count
    is_active: Union[int, float] = raw_data.is_active
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "code": code,
        "is_active": is_active,
        "used_count": used_count,
        "description": description,
        "usage_limit": usage_limit,
        "created_at_dt": created_at_dt,
        "discount_type": discount_type,
        "expires_at_dt": expires_at_dt,
        "discount_value": discount_value,
        "min_order_amount": min_order_amount,
        "max_discount_amount": max_discount_amount,
    }
    new_coupons = models.Coupons(**record_to_be_added)
    db.add(new_coupons)
    db.commit()
    db.refresh(new_coupons)
    coupons_inserted_record = new_coupons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_inserted_record": coupons_inserted_record},
    }
    return res


async def get_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    user_addresses_one = query.first()

    user_addresses_one = (
        (
            user_addresses_one.to_dict()
            if hasattr(user_addresses_one, "to_dict")
            else vars(user_addresses_one)
        )
        if user_addresses_one
        else user_addresses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_one": user_addresses_one},
    }
    return res


async def post_user_addresses(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserAddresses,
):
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    address_line: str = raw_data.address_line
    city: str = raw_data.city
    state: str = raw_data.state
    pincode: str = raw_data.pincode
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "city": city,
        "label": label,
        "phone": phone,
        "state": state,
        "pincode": pincode,
        "user_id": user_id,
        "full_name": full_name,
        "is_default": is_default,
        "address_line": address_line,
        "created_at_dt": created_at_dt,
    }
    new_user_addresses = models.UserAddresses(**record_to_be_added)
    db.add(new_user_addresses)
    db.commit()
    db.refresh(new_user_addresses)
    user_addresses_inserted_record = new_user_addresses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_inserted_record": user_addresses_inserted_record},
    }
    return res


async def put_user_addresses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserAddressesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    address_line: str = raw_data.address_line
    city: str = raw_data.city
    state: str = raw_data.state
    pincode: str = raw_data.pincode
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))
    user_addresses_edited_record = query.first()

    if user_addresses_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "label": label,
            "phone": phone,
            "state": state,
            "pincode": pincode,
            "user_id": user_id,
            "full_name": full_name,
            "is_default": is_default,
            "address_line": address_line,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_addresses_edited_record, key, value)

        db.commit()

        db.refresh(user_addresses_edited_record)

        user_addresses_edited_record = (
            user_addresses_edited_record.to_dict()
            if hasattr(user_addresses_edited_record, "to_dict")
            else vars(user_addresses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_edited_record": user_addresses_edited_record},
    }
    return res


async def delete_product_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductTags)
    query = query.filter(and_(models.ProductTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_tags_deleted = record_to_delete.to_dict()
    else:
        product_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_deleted": product_tags_deleted},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    brand: str = raw_data.brand
    sku: str = raw_data.sku
    price: float = raw_data.price
    discount_percent: float = raw_data.discount_percent
    final_price: float = raw_data.final_price
    stock: Union[int, float] = raw_data.stock
    average_rating: float = raw_data.average_rating
    review_count: Union[int, float] = raw_data.review_count
    is_featured: Union[int, float] = raw_data.is_featured
    is_best_seller: Union[int, float] = raw_data.is_best_seller
    is_new_arrival: Union[int, float] = raw_data.is_new_arrival
    is_active: Union[int, float] = raw_data.is_active
    meta_title: str = raw_data.meta_title
    meta_description: str = raw_data.meta_description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "sku": sku,
        "name": name,
        "slug": slug,
        "brand": brand,
        "price": price,
        "stock": stock,
        "is_active": is_active,
        "meta_title": meta_title,
        "category_id": category_id,
        "description": description,
        "final_price": final_price,
        "is_featured": is_featured,
        "review_count": review_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "average_rating": average_rating,
        "is_best_seller": is_best_seller,
        "is_new_arrival": is_new_arrival,
        "discount_percent": discount_percent,
        "meta_description": meta_description,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    brand: str = raw_data.brand
    sku: str = raw_data.sku
    price: float = raw_data.price
    discount_percent: float = raw_data.discount_percent
    final_price: float = raw_data.final_price
    stock: Union[int, float] = raw_data.stock
    average_rating: float = raw_data.average_rating
    review_count: Union[int, float] = raw_data.review_count
    is_featured: Union[int, float] = raw_data.is_featured
    is_best_seller: Union[int, float] = raw_data.is_best_seller
    is_new_arrival: Union[int, float] = raw_data.is_new_arrival
    is_active: Union[int, float] = raw_data.is_active
    meta_title: str = raw_data.meta_title
    meta_description: str = raw_data.meta_description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "sku": sku,
            "name": name,
            "slug": slug,
            "brand": brand,
            "price": price,
            "stock": stock,
            "is_active": is_active,
            "meta_title": meta_title,
            "category_id": category_id,
            "description": description,
            "final_price": final_price,
            "is_featured": is_featured,
            "review_count": review_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "average_rating": average_rating,
            "is_best_seller": is_best_seller,
            "is_new_arrival": is_new_arrival,
            "discount_percent": discount_percent,
            "meta_description": meta_description,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
    return res


async def get_product_specifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductSpecifications)
    query = query.filter(and_(models.ProductSpecifications.id == id))

    product_specifications_one = query.first()

    product_specifications_one = (
        (
            product_specifications_one.to_dict()
            if hasattr(product_specifications_one, "to_dict")
            else vars(product_specifications_one)
        )
        if product_specifications_one
        else product_specifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_specifications_one": product_specifications_one},
    }
    return res


async def post_product_specifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductSpecifications,
):
    product_id: Union[int, float] = raw_data.product_id
    spec_key: str = raw_data.spec_key
    spec_value: str = raw_data.spec_value
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "spec_key": spec_key,
        "product_id": product_id,
        "sort_order": sort_order,
        "spec_value": spec_value,
    }
    new_product_specifications = models.ProductSpecifications(**record_to_be_added)
    db.add(new_product_specifications)
    db.commit()
    db.refresh(new_product_specifications)
    product_specifications_inserted_record = new_product_specifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_specifications_inserted_record": product_specifications_inserted_record
        },
    }
    return res


async def put_product_specifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductSpecificationsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    spec_key: str = raw_data.spec_key
    spec_value: str = raw_data.spec_value
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.ProductSpecifications)
    query = query.filter(and_(models.ProductSpecifications.id == id))
    product_specifications_edited_record = query.first()

    if product_specifications_edited_record:
        for key, value in {
            "id": id,
            "spec_key": spec_key,
            "product_id": product_id,
            "sort_order": sort_order,
            "spec_value": spec_value,
        }.items():
            setattr(product_specifications_edited_record, key, value)

        db.commit()

        db.refresh(product_specifications_edited_record)

        product_specifications_edited_record = (
            product_specifications_edited_record.to_dict()
            if hasattr(product_specifications_edited_record, "to_dict")
            else vars(product_specifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_specifications_edited_record": product_specifications_edited_record
        },
    }
    return res


async def get_hero_banners_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HeroBanners)
    query = query.filter(and_(models.HeroBanners.id == id))

    hero_banners_one = query.first()

    hero_banners_one = (
        (
            hero_banners_one.to_dict()
            if hasattr(hero_banners_one, "to_dict")
            else vars(hero_banners_one)
        )
        if hero_banners_one
        else hero_banners_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_banners_one": hero_banners_one},
    }
    return res


async def put_coupons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCouponsId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    description: str = raw_data.description
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    min_order_amount: float = raw_data.min_order_amount
    max_discount_amount: float = raw_data.max_discount_amount
    usage_limit: Union[int, float] = raw_data.usage_limit
    used_count: Union[int, float] = raw_data.used_count
    is_active: Union[int, float] = raw_data.is_active
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Coupons)
    query = query.filter(and_(models.Coupons.id == id))
    coupons_edited_record = query.first()

    if coupons_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "is_active": is_active,
            "used_count": used_count,
            "description": description,
            "usage_limit": usage_limit,
            "created_at_dt": created_at_dt,
            "discount_type": discount_type,
            "expires_at_dt": expires_at_dt,
            "discount_value": discount_value,
            "min_order_amount": min_order_amount,
            "max_discount_amount": max_discount_amount,
        }.items():
            setattr(coupons_edited_record, key, value)

        db.commit()

        db.refresh(coupons_edited_record)

        coupons_edited_record = (
            coupons_edited_record.to_dict()
            if hasattr(coupons_edited_record, "to_dict")
            else vars(coupons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_edited_record": coupons_edited_record},
    }
    return res


async def delete_coupons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Coupons)
    query = query.filter(and_(models.Coupons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        coupons_deleted = record_to_delete.to_dict()
    else:
        coupons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_deleted": coupons_deleted},
    }
    return res


async def post_hero_banners(
    request: Request,
    db: Session,
    raw_data: schemas.PostHeroBanners,
):
    title: str = raw_data.title
    subtitle: str = raw_data.subtitle
    image_url: str = raw_data.image_url
    cta_label: str = raw_data.cta_label
    cta_url: str = raw_data.cta_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "cta_url": cta_url,
        "subtitle": subtitle,
        "cta_label": cta_label,
        "image_url": image_url,
        "is_active": is_active,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_hero_banners = models.HeroBanners(**record_to_be_added)
    db.add(new_hero_banners)
    db.commit()
    db.refresh(new_hero_banners)
    hero_banners_inserted_record = new_hero_banners.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_banners_inserted_record": hero_banners_inserted_record},
    }
    return res


async def delete_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        orders_deleted = record_to_delete.to_dict()
    else:
        orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_deleted": orders_deleted},
    }
    return res


async def delete_product_specifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductSpecifications)
    query = query.filter(and_(models.ProductSpecifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_specifications_deleted = record_to_delete.to_dict()
    else:
        product_specifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_specifications_deleted": product_specifications_deleted},
    }
    return res


async def put_hero_banners_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHeroBannersId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    subtitle: str = raw_data.subtitle
    image_url: str = raw_data.image_url
    cta_label: str = raw_data.cta_label
    cta_url: str = raw_data.cta_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HeroBanners)
    query = query.filter(and_(models.HeroBanners.id == id))
    hero_banners_edited_record = query.first()

    if hero_banners_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "cta_url": cta_url,
            "subtitle": subtitle,
            "cta_label": cta_label,
            "image_url": image_url,
            "is_active": is_active,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(hero_banners_edited_record, key, value)

        db.commit()

        db.refresh(hero_banners_edited_record)

        hero_banners_edited_record = (
            hero_banners_edited_record.to_dict()
            if hasattr(hero_banners_edited_record, "to_dict")
            else vars(hero_banners_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_banners_edited_record": hero_banners_edited_record},
    }
    return res


async def delete_hero_banners_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HeroBanners)
    query = query.filter(and_(models.HeroBanners.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hero_banners_deleted = record_to_delete.to_dict()
    else:
        hero_banners_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_banners_deleted": hero_banners_deleted},
    }
    return res


async def post_recently_viewed(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecentlyViewed,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "product_id": product_id,
        "viewed_at_dt": viewed_at_dt,
    }
    new_recently_viewed = models.RecentlyViewed(**record_to_be_added)
    db.add(new_recently_viewed)
    db.commit()
    db.refresh(new_recently_viewed)
    recently_viewed_inserted_record = new_recently_viewed.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recently_viewed_inserted_record": recently_viewed_inserted_record},
    }
    return res


async def delete_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_addresses_deleted = record_to_delete.to_dict()
    else:
        user_addresses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_deleted": user_addresses_deleted},
    }
    return res


async def put_recently_viewed_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecentlyViewedId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)

    query = db.query(models.RecentlyViewed)
    query = query.filter(and_(models.RecentlyViewed.id == id))
    recently_viewed_edited_record = query.first()

    if recently_viewed_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "product_id": product_id,
            "viewed_at_dt": viewed_at_dt,
        }.items():
            setattr(recently_viewed_edited_record, key, value)

        db.commit()

        db.refresh(recently_viewed_edited_record)

        recently_viewed_edited_record = (
            recently_viewed_edited_record.to_dict()
            if hasattr(recently_viewed_edited_record, "to_dict")
            else vars(recently_viewed_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recently_viewed_edited_record": recently_viewed_edited_record},
    }
    return res


async def delete_recently_viewed_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecentlyViewed)
    query = query.filter(and_(models.RecentlyViewed.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recently_viewed_deleted = record_to_delete.to_dict()
    else:
        recently_viewed_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recently_viewed_deleted": recently_viewed_deleted},
    }
    return res


async def get_order_status_history(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderStatusHistory)

    order_status_history_all = query.all()
    order_status_history_all = (
        [new_data.to_dict() for new_data in order_status_history_all]
        if order_status_history_all
        else order_status_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_status_history_all": order_status_history_all},
    }
    return res


async def get_product_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))

    product_reviews_one = query.first()

    product_reviews_one = (
        (
            product_reviews_one.to_dict()
            if hasattr(product_reviews_one, "to_dict")
            else vars(product_reviews_one)
        )
        if product_reviews_one
        else product_reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_one": product_reviews_one},
    }
    return res


async def get_order_status_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderStatusHistory)
    query = query.filter(and_(models.OrderStatusHistory.id == id))

    order_status_history_one = query.first()

    order_status_history_one = (
        (
            order_status_history_one.to_dict()
            if hasattr(order_status_history_one, "to_dict")
            else vars(order_status_history_one)
        )
        if order_status_history_one
        else order_status_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_status_history_one": order_status_history_one},
    }
    return res


async def post_order_status_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderStatusHistory,
):
    order_id: Union[int, float] = raw_data.order_id
    status: str = raw_data.status
    note: str = raw_data.note
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    record_to_be_added = {
        "note": note,
        "status": status,
        "order_id": order_id,
        "changed_at_dt": changed_at_dt,
    }
    new_order_status_history = models.OrderStatusHistory(**record_to_be_added)
    db.add(new_order_status_history)
    db.commit()
    db.refresh(new_order_status_history)
    order_status_history_inserted_record = new_order_status_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "order_status_history_inserted_record": order_status_history_inserted_record
        },
    }
    return res


async def put_order_status_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderStatusHistoryId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    status: str = raw_data.status
    note: str = raw_data.note
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    query = db.query(models.OrderStatusHistory)
    query = query.filter(and_(models.OrderStatusHistory.id == id))
    order_status_history_edited_record = query.first()

    if order_status_history_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "status": status,
            "order_id": order_id,
            "changed_at_dt": changed_at_dt,
        }.items():
            setattr(order_status_history_edited_record, key, value)

        db.commit()

        db.refresh(order_status_history_edited_record)

        order_status_history_edited_record = (
            order_status_history_edited_record.to_dict()
            if hasattr(order_status_history_edited_record, "to_dict")
            else vars(order_status_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "order_status_history_edited_record": order_status_history_edited_record
        },
    }
    return res


async def post_product_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductReviews,
):
    product_id: Union[int, float] = raw_data.product_id
    user_id: Union[int, float] = raw_data.user_id
    rating: Union[int, float] = raw_data.rating
    title: str = raw_data.title
    body: str = raw_data.body
    is_approved: Union[int, float] = raw_data.is_approved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "rating": rating,
        "user_id": user_id,
        "product_id": product_id,
        "is_approved": is_approved,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_product_reviews = models.ProductReviews(**record_to_be_added)
    db.add(new_product_reviews)
    db.commit()
    db.refresh(new_product_reviews)
    product_reviews_inserted_record = new_product_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_inserted_record": product_reviews_inserted_record},
    }
    return res


async def put_product_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductReviewsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    user_id: Union[int, float] = raw_data.user_id
    rating: Union[int, float] = raw_data.rating
    title: str = raw_data.title
    body: str = raw_data.body
    is_approved: Union[int, float] = raw_data.is_approved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))
    product_reviews_edited_record = query.first()

    if product_reviews_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "rating": rating,
            "user_id": user_id,
            "product_id": product_id,
            "is_approved": is_approved,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(product_reviews_edited_record, key, value)

        db.commit()

        db.refresh(product_reviews_edited_record)

        product_reviews_edited_record = (
            product_reviews_edited_record.to_dict()
            if hasattr(product_reviews_edited_record, "to_dict")
            else vars(product_reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_edited_record": product_reviews_edited_record},
    }
    return res


async def delete_product_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_reviews_deleted = record_to_delete.to_dict()
    else:
        product_reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_deleted": product_reviews_deleted},
    }
    return res


async def delete_order_status_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderStatusHistory)
    query = query.filter(and_(models.OrderStatusHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_status_history_deleted = record_to_delete.to_dict()
    else:
        order_status_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_status_history_deleted": order_status_history_deleted},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    avatar_url: str = raw_data.avatar_url
    google_id: str = raw_data.google_id
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "phone": phone,
        "user_id": user_id,
        "google_id": google_id,
        "avatar_url": avatar_url,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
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


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    avatar_url: str = raw_data.avatar_url
    google_id: str = raw_data.google_id
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "phone": phone,
            "user_id": user_id,
            "google_id": google_id,
            "avatar_url": avatar_url,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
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


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def post_wishlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostWishlists,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
    }
    new_wishlists = models.Wishlists(**record_to_be_added)
    db.add(new_wishlists)
    db.commit()
    db.refresh(new_wishlists)
    wishlists_inserted_record = new_wishlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_inserted_record": wishlists_inserted_record},
    }
    return res


async def put_wishlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWishlistsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))
    wishlists_edited_record = query.first()

    if wishlists_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(wishlists_edited_record, key, value)

        db.commit()

        db.refresh(wishlists_edited_record)

        wishlists_edited_record = (
            wishlists_edited_record.to_dict()
            if hasattr(wishlists_edited_record, "to_dict")
            else vars(wishlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_edited_record": wishlists_edited_record},
    }
    return res


async def delete_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wishlists_deleted = record_to_delete.to_dict()
    else:
        wishlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_deleted": wishlists_deleted},
    }
    return res


async def get_blog_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.BlogPosts)

    blog_posts_all = query.all()
    blog_posts_all = (
        [new_data.to_dict() for new_data in blog_posts_all]
        if blog_posts_all
        else blog_posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_posts_all": blog_posts_all},
    }
    return res


async def get_blog_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BlogPosts)
    query = query.filter(and_(models.BlogPosts.id == id))

    blog_posts_one = query.first()

    blog_posts_one = (
        (
            blog_posts_one.to_dict()
            if hasattr(blog_posts_one, "to_dict")
            else vars(blog_posts_one)
        )
        if blog_posts_one
        else blog_posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_posts_one": blog_posts_one},
    }
    return res


async def get_product_images(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductImages)

    product_images_all = query.all()
    product_images_all = (
        [new_data.to_dict() for new_data in product_images_all]
        if product_images_all
        else product_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_all": product_images_all},
    }
    return res


async def get_cart_items(
    request: Request,
    db: Session,
):

    query = db.query(models.CartItems)

    cart_items_all = query.all()
    cart_items_all = (
        [new_data.to_dict() for new_data in cart_items_all]
        if cart_items_all
        else cart_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_all": cart_items_all},
    }
    return res


async def get_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    cart_items_one = query.first()

    cart_items_one = (
        (
            cart_items_one.to_dict()
            if hasattr(cart_items_one, "to_dict")
            else vars(cart_items_one)
        )
        if cart_items_one
        else cart_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_one": cart_items_one},
    }
    return res


async def post_cart_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostCartItems,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "quantity": quantity,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_cart_items = models.CartItems(**record_to_be_added)
    db.add(new_cart_items)
    db.commit()
    db.refresh(new_cart_items)
    cart_items_inserted_record = new_cart_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_inserted_record": cart_items_inserted_record},
    }
    return res


async def get_wishlists(
    request: Request,
    db: Session,
):

    query = db.query(models.Wishlists)

    wishlists_all = query.all()
    wishlists_all = (
        [new_data.to_dict() for new_data in wishlists_all]
        if wishlists_all
        else wishlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_all": wishlists_all},
    }
    return res


async def get_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))

    wishlists_one = query.first()

    wishlists_one = (
        (
            wishlists_one.to_dict()
            if hasattr(wishlists_one, "to_dict")
            else vars(wishlists_one)
        )
        if wishlists_one
        else wishlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_one": wishlists_one},
    }
    return res


async def get_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderItems)

    order_items_all = query.all()
    order_items_all = (
        [new_data.to_dict() for new_data in order_items_all]
        if order_items_all
        else order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_all": order_items_all},
    }
    return res


async def get_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    order_items_one = query.first()

    order_items_one = (
        (
            order_items_one.to_dict()
            if hasattr(order_items_one, "to_dict")
            else vars(order_items_one)
        )
        if order_items_one
        else order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_one": order_items_one},
    }
    return res


async def get_blog_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.BlogCategories)

    blog_categories_all = query.all()
    blog_categories_all = (
        [new_data.to_dict() for new_data in blog_categories_all]
        if blog_categories_all
        else blog_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_categories_all": blog_categories_all},
    }
    return res


async def get_user_addresses(
    request: Request,
    db: Session,
):

    query = db.query(models.UserAddresses)

    user_addresses_all = query.all()
    user_addresses_all = (
        [new_data.to_dict() for new_data in user_addresses_all]
        if user_addresses_all
        else user_addresses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_all": user_addresses_all},
    }
    return res


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def get_newsletter_subscribers(
    request: Request,
    db: Session,
):

    query = db.query(models.NewsletterSubscribers)

    newsletter_subscribers_all = query.all()
    newsletter_subscribers_all = (
        [new_data.to_dict() for new_data in newsletter_subscribers_all]
        if newsletter_subscribers_all
        else newsletter_subscribers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"newsletter_subscribers_all": newsletter_subscribers_all},
    }
    return res


async def get_contact_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ContactMessages)

    contact_messages_all = query.all()
    contact_messages_all = (
        [new_data.to_dict() for new_data in contact_messages_all]
        if contact_messages_all
        else contact_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_all": contact_messages_all},
    }
    return res


async def get_coupons(
    request: Request,
    db: Session,
):

    query = db.query(models.Coupons)

    coupons_all = query.all()
    coupons_all = (
        [new_data.to_dict() for new_data in coupons_all] if coupons_all else coupons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_all": coupons_all},
    }
    return res


async def get_coupons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Coupons)
    query = query.filter(and_(models.Coupons.id == id))

    coupons_one = query.first()

    coupons_one = (
        (
            coupons_one.to_dict()
            if hasattr(coupons_one, "to_dict")
            else vars(coupons_one)
        )
        if coupons_one
        else coupons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coupons_one": coupons_one},
    }
    return res


async def post_blog_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostBlogPosts,
):
    blog_category_id: Union[int, float] = raw_data.blog_category_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    title: str = raw_data.title
    slug: str = raw_data.slug
    excerpt: str = raw_data.excerpt
    body: str = raw_data.body
    cover_image_url: str = raw_data.cover_image_url
    is_published: Union[int, float] = raw_data.is_published
    meta_title: str = raw_data.meta_title
    meta_description: str = raw_data.meta_description
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "slug": slug,
        "title": title,
        "excerpt": excerpt,
        "meta_title": meta_title,
        "is_published": is_published,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "author_user_id": author_user_id,
        "cover_image_url": cover_image_url,
        "published_at_dt": published_at_dt,
        "blog_category_id": blog_category_id,
        "meta_description": meta_description,
    }
    new_blog_posts = models.BlogPosts(**record_to_be_added)
    db.add(new_blog_posts)
    db.commit()
    db.refresh(new_blog_posts)
    blog_posts_inserted_record = new_blog_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_posts_inserted_record": blog_posts_inserted_record},
    }
    return res


async def put_blog_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBlogPostsId,
):
    id: str = raw_data.id
    blog_category_id: Union[int, float] = raw_data.blog_category_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    title: str = raw_data.title
    slug: str = raw_data.slug
    excerpt: str = raw_data.excerpt
    body: str = raw_data.body
    cover_image_url: str = raw_data.cover_image_url
    is_published: Union[int, float] = raw_data.is_published
    meta_title: str = raw_data.meta_title
    meta_description: str = raw_data.meta_description
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.BlogPosts)
    query = query.filter(and_(models.BlogPosts.id == id))
    blog_posts_edited_record = query.first()

    if blog_posts_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "slug": slug,
            "title": title,
            "excerpt": excerpt,
            "meta_title": meta_title,
            "is_published": is_published,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "author_user_id": author_user_id,
            "cover_image_url": cover_image_url,
            "published_at_dt": published_at_dt,
            "blog_category_id": blog_category_id,
            "meta_description": meta_description,
        }.items():
            setattr(blog_posts_edited_record, key, value)

        db.commit()

        db.refresh(blog_posts_edited_record)

        blog_posts_edited_record = (
            blog_posts_edited_record.to_dict()
            if hasattr(blog_posts_edited_record, "to_dict")
            else vars(blog_posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_posts_edited_record": blog_posts_edited_record},
    }
    return res


async def delete_blog_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BlogPosts)
    query = query.filter(and_(models.BlogPosts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        blog_posts_deleted = record_to_delete.to_dict()
    else:
        blog_posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_posts_deleted": blog_posts_deleted},
    }
    return res


async def get_brand_partners(
    request: Request,
    db: Session,
):

    query = db.query(models.BrandPartners)

    brand_partners_all = query.all()
    brand_partners_all = (
        [new_data.to_dict() for new_data in brand_partners_all]
        if brand_partners_all
        else brand_partners_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_partners_all": brand_partners_all},
    }
    return res


async def get_brand_partners_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrandPartners)
    query = query.filter(and_(models.BrandPartners.id == id))

    brand_partners_one = query.first()

    brand_partners_one = (
        (
            brand_partners_one.to_dict()
            if hasattr(brand_partners_one, "to_dict")
            else vars(brand_partners_one)
        )
        if brand_partners_one
        else brand_partners_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_partners_one": brand_partners_one},
    }
    return res


async def post_brand_partners(
    request: Request,
    db: Session,
    raw_data: schemas.PostBrandPartners,
):
    name: str = raw_data.name
    logo_url: str = raw_data.logo_url
    website_url: str = raw_data.website_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "logo_url": logo_url,
        "is_active": is_active,
        "sort_order": sort_order,
        "website_url": website_url,
        "created_at_dt": created_at_dt,
    }
    new_brand_partners = models.BrandPartners(**record_to_be_added)
    db.add(new_brand_partners)
    db.commit()
    db.refresh(new_brand_partners)
    brand_partners_inserted_record = new_brand_partners.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_partners_inserted_record": brand_partners_inserted_record},
    }
    return res


async def put_brand_partners_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBrandPartnersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    logo_url: str = raw_data.logo_url
    website_url: str = raw_data.website_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BrandPartners)
    query = query.filter(and_(models.BrandPartners.id == id))
    brand_partners_edited_record = query.first()

    if brand_partners_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "logo_url": logo_url,
            "is_active": is_active,
            "sort_order": sort_order,
            "website_url": website_url,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(brand_partners_edited_record, key, value)

        db.commit()

        db.refresh(brand_partners_edited_record)

        brand_partners_edited_record = (
            brand_partners_edited_record.to_dict()
            if hasattr(brand_partners_edited_record, "to_dict")
            else vars(brand_partners_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_partners_edited_record": brand_partners_edited_record},
    }
    return res


async def delete_brand_partners_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrandPartners)
    query = query.filter(and_(models.BrandPartners.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        brand_partners_deleted = record_to_delete.to_dict()
    else:
        brand_partners_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_partners_deleted": brand_partners_deleted},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    icon_url: str = raw_data.icon_url
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "icon_url": icon_url,
        "is_active": is_active,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def get_blog_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BlogCategories)
    query = query.filter(and_(models.BlogCategories.id == id))

    blog_categories_one = query.first()

    blog_categories_one = (
        (
            blog_categories_one.to_dict()
            if hasattr(blog_categories_one, "to_dict")
            else vars(blog_categories_one)
        )
        if blog_categories_one
        else blog_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_categories_one": blog_categories_one},
    }
    return res


async def post_blog_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostBlogCategories,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {"name": name, "slug": slug, "created_at_dt": created_at_dt}
    new_blog_categories = models.BlogCategories(**record_to_be_added)
    db.add(new_blog_categories)
    db.commit()
    db.refresh(new_blog_categories)
    blog_categories_inserted_record = new_blog_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_categories_inserted_record": blog_categories_inserted_record},
    }
    return res


async def get_newsletter_subscribers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NewsletterSubscribers)
    query = query.filter(and_(models.NewsletterSubscribers.id == id))

    newsletter_subscribers_one = query.first()

    newsletter_subscribers_one = (
        (
            newsletter_subscribers_one.to_dict()
            if hasattr(newsletter_subscribers_one, "to_dict")
            else vars(newsletter_subscribers_one)
        )
        if newsletter_subscribers_one
        else newsletter_subscribers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"newsletter_subscribers_one": newsletter_subscribers_one},
    }
    return res


async def post_newsletter_subscribers(
    request: Request,
    db: Session,
    raw_data: schemas.PostNewsletterSubscribers,
):
    email: str = raw_data.email
    is_active: Union[int, float] = raw_data.is_active
    subscribed_at_dt: str = convert_to_datetime(raw_data.subscribed_at_dt)
    unsubscribed_at_dt: str = convert_to_datetime(raw_data.unsubscribed_at_dt)

    record_to_be_added = {
        "email": email,
        "is_active": is_active,
        "subscribed_at_dt": subscribed_at_dt,
        "unsubscribed_at_dt": unsubscribed_at_dt,
    }
    new_newsletter_subscribers = models.NewsletterSubscribers(**record_to_be_added)
    db.add(new_newsletter_subscribers)
    db.commit()
    db.refresh(new_newsletter_subscribers)
    newsletter_subscribers_inserted_record = new_newsletter_subscribers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "newsletter_subscribers_inserted_record": newsletter_subscribers_inserted_record
        },
    }
    return res


async def post_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    product_name: str = raw_data.product_name
    product_image_url: str = raw_data.product_image_url
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount_percent: float = raw_data.discount_percent
    line_total: float = raw_data.line_total

    record_to_be_added = {
        "order_id": order_id,
        "quantity": quantity,
        "line_total": line_total,
        "product_id": product_id,
        "unit_price": unit_price,
        "product_name": product_name,
        "discount_percent": discount_percent,
        "product_image_url": product_image_url,
    }
    new_order_items = models.OrderItems(**record_to_be_added)
    db.add(new_order_items)
    db.commit()
    db.refresh(new_order_items)
    order_items_inserted_record = new_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_inserted_record": order_items_inserted_record},
    }
    return res


async def put_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    product_name: str = raw_data.product_name
    product_image_url: str = raw_data.product_image_url
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount_percent: float = raw_data.discount_percent
    line_total: float = raw_data.line_total

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))
    order_items_edited_record = query.first()

    if order_items_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "quantity": quantity,
            "line_total": line_total,
            "product_id": product_id,
            "unit_price": unit_price,
            "product_name": product_name,
            "discount_percent": discount_percent,
            "product_image_url": product_image_url,
        }.items():
            setattr(order_items_edited_record, key, value)

        db.commit()

        db.refresh(order_items_edited_record)

        order_items_edited_record = (
            order_items_edited_record.to_dict()
            if hasattr(order_items_edited_record, "to_dict")
            else vars(order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_edited_record": order_items_edited_record},
    }
    return res


async def put_newsletter_subscribers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNewsletterSubscribersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    is_active: Union[int, float] = raw_data.is_active
    subscribed_at_dt: str = convert_to_datetime(raw_data.subscribed_at_dt)
    unsubscribed_at_dt: str = convert_to_datetime(raw_data.unsubscribed_at_dt)

    query = db.query(models.NewsletterSubscribers)
    query = query.filter(and_(models.NewsletterSubscribers.id == id))
    newsletter_subscribers_edited_record = query.first()

    if newsletter_subscribers_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "is_active": is_active,
            "subscribed_at_dt": subscribed_at_dt,
            "unsubscribed_at_dt": unsubscribed_at_dt,
        }.items():
            setattr(newsletter_subscribers_edited_record, key, value)

        db.commit()

        db.refresh(newsletter_subscribers_edited_record)

        newsletter_subscribers_edited_record = (
            newsletter_subscribers_edited_record.to_dict()
            if hasattr(newsletter_subscribers_edited_record, "to_dict")
            else vars(newsletter_subscribers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "newsletter_subscribers_edited_record": newsletter_subscribers_edited_record
        },
    }
    return res


async def delete_newsletter_subscribers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NewsletterSubscribers)
    query = query.filter(and_(models.NewsletterSubscribers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        newsletter_subscribers_deleted = record_to_delete.to_dict()
    else:
        newsletter_subscribers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"newsletter_subscribers_deleted": newsletter_subscribers_deleted},
    }
    return res


async def get_product_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductReviews)

    product_reviews_all = query.all()
    product_reviews_all = (
        [new_data.to_dict() for new_data in product_reviews_all]
        if product_reviews_all
        else product_reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_all": product_reviews_all},
    }
    return res


async def put_blog_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBlogCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BlogCategories)
    query = query.filter(and_(models.BlogCategories.id == id))
    blog_categories_edited_record = query.first()

    if blog_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(blog_categories_edited_record, key, value)

        db.commit()

        db.refresh(blog_categories_edited_record)

        blog_categories_edited_record = (
            blog_categories_edited_record.to_dict()
            if hasattr(blog_categories_edited_record, "to_dict")
            else vars(blog_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_categories_edited_record": blog_categories_edited_record},
    }
    return res


async def delete_blog_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BlogCategories)
    query = query.filter(and_(models.BlogCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        blog_categories_deleted = record_to_delete.to_dict()
    else:
        blog_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blog_categories_deleted": blog_categories_deleted},
    }
    return res


async def put_cart_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCartItemsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))
    cart_items_edited_record = query.first()

    if cart_items_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "quantity": quantity,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(cart_items_edited_record, key, value)

        db.commit()

        db.refresh(cart_items_edited_record)

        cart_items_edited_record = (
            cart_items_edited_record.to_dict()
            if hasattr(cart_items_edited_record, "to_dict")
            else vars(cart_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_edited_record": cart_items_edited_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    icon_url: str = raw_data.icon_url
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "icon_url": icon_url,
            "is_active": is_active,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_items_deleted = record_to_delete.to_dict()
    else:
        order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_deleted": order_items_deleted},
    }
    return res


async def delete_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cart_items_deleted = record_to_delete.to_dict()
    else:
        cart_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_deleted": cart_items_deleted},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def get_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    product_images_one = query.first()

    product_images_one = (
        (
            product_images_one.to_dict()
            if hasattr(product_images_one, "to_dict")
            else vars(product_images_one)
        )
        if product_images_one
        else product_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_one": product_images_one},
    }
    return res


async def post_product_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductImages,
):
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "is_primary": is_primary,
        "product_id": product_id,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_product_images = models.ProductImages(**record_to_be_added)
    db.add(new_product_images)
    db.commit()
    db.refresh(new_product_images)
    product_images_inserted_record = new_product_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_inserted_record": product_images_inserted_record},
    }
    return res


async def put_product_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductImagesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))
    product_images_edited_record = query.first()

    if product_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "is_primary": is_primary,
            "product_id": product_id,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(product_images_edited_record, key, value)

        db.commit()

        db.refresh(product_images_edited_record)

        product_images_edited_record = (
            product_images_edited_record.to_dict()
            if hasattr(product_images_edited_record, "to_dict")
            else vars(product_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_edited_record": product_images_edited_record},
    }
    return res


async def delete_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_images_deleted = record_to_delete.to_dict()
    else:
        product_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_deleted": product_images_deleted},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    type: str = raw_data.type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "type": type,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    type: str = raw_data.type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "type": type,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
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


async def get_contact_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactMessages)
    query = query.filter(and_(models.ContactMessages.id == id))

    contact_messages_one = query.first()

    contact_messages_one = (
        (
            contact_messages_one.to_dict()
            if hasattr(contact_messages_one, "to_dict")
            else vars(contact_messages_one)
        )
        if contact_messages_one
        else contact_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_one": contact_messages_one},
    }
    return res


async def post_contact_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostContactMessages,
):
    name: str = raw_data.name
    email: str = raw_data.email
    phone: str = raw_data.phone
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "email": email,
        "phone": phone,
        "is_read": is_read,
        "message": message,
        "created_at_dt": created_at_dt,
    }
    new_contact_messages = models.ContactMessages(**record_to_be_added)
    db.add(new_contact_messages)
    db.commit()
    db.refresh(new_contact_messages)
    contact_messages_inserted_record = new_contact_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_inserted_record": contact_messages_inserted_record},
    }
    return res


async def put_contact_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContactMessagesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    email: str = raw_data.email
    phone: str = raw_data.phone
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ContactMessages)
    query = query.filter(and_(models.ContactMessages.id == id))
    contact_messages_edited_record = query.first()

    if contact_messages_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "email": email,
            "phone": phone,
            "is_read": is_read,
            "message": message,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(contact_messages_edited_record, key, value)

        db.commit()

        db.refresh(contact_messages_edited_record)

        contact_messages_edited_record = (
            contact_messages_edited_record.to_dict()
            if hasattr(contact_messages_edited_record, "to_dict")
            else vars(contact_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_edited_record": contact_messages_edited_record},
    }
    return res


async def get_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.Orders)

    orders_all = query.all()
    orders_all = (
        [new_data.to_dict() for new_data in orders_all] if orders_all else orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_all": orders_all},
    }
    return res


async def get_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    orders_one = query.first()

    orders_one = (
        (orders_one.to_dict() if hasattr(orders_one, "to_dict") else vars(orders_one))
        if orders_one
        else orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_one": orders_one},
    }
    return res


async def post_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrders,
):
    user_id: Union[int, float] = raw_data.user_id
    shipping_name: str = raw_data.shipping_name
    shipping_phone: str = raw_data.shipping_phone
    shipping_email: str = raw_data.shipping_email
    shipping_address: str = raw_data.shipping_address
    shipping_city: str = raw_data.shipping_city
    shipping_state: str = raw_data.shipping_state
    shipping_pincode: str = raw_data.shipping_pincode
    payment_method: str = raw_data.payment_method
    payment_status: str = raw_data.payment_status
    razorpay_order_id: str = raw_data.razorpay_order_id
    razorpay_payment_id: str = raw_data.razorpay_payment_id
    coupon_code: str = raw_data.coupon_code
    discount_amount: float = raw_data.discount_amount
    subtotal: float = raw_data.subtotal
    shipping_fee: float = raw_data.shipping_fee
    gst_amount: float = raw_data.gst_amount
    total_amount: float = raw_data.total_amount
    order_status: str = raw_data.order_status
    tracking_number: str = raw_data.tracking_number
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "subtotal": subtotal,
        "gst_amount": gst_amount,
        "coupon_code": coupon_code,
        "order_status": order_status,
        "shipping_fee": shipping_fee,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "shipping_city": shipping_city,
        "shipping_name": shipping_name,
        "updated_at_dt": updated_at_dt,
        "payment_method": payment_method,
        "payment_status": payment_status,
        "shipping_email": shipping_email,
        "shipping_phone": shipping_phone,
        "shipping_state": shipping_state,
        "discount_amount": discount_amount,
        "tracking_number": tracking_number,
        "shipping_address": shipping_address,
        "shipping_pincode": shipping_pincode,
        "razorpay_order_id": razorpay_order_id,
        "razorpay_payment_id": razorpay_payment_id,
    }
    new_orders = models.Orders(**record_to_be_added)
    db.add(new_orders)
    db.commit()
    db.refresh(new_orders)
    orders_inserted_record = new_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_inserted_record": orders_inserted_record},
    }
    return res


async def put_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrdersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    shipping_name: str = raw_data.shipping_name
    shipping_phone: str = raw_data.shipping_phone
    shipping_email: str = raw_data.shipping_email
    shipping_address: str = raw_data.shipping_address
    shipping_city: str = raw_data.shipping_city
    shipping_state: str = raw_data.shipping_state
    shipping_pincode: str = raw_data.shipping_pincode
    payment_method: str = raw_data.payment_method
    payment_status: str = raw_data.payment_status
    razorpay_order_id: str = raw_data.razorpay_order_id
    razorpay_payment_id: str = raw_data.razorpay_payment_id
    coupon_code: str = raw_data.coupon_code
    discount_amount: float = raw_data.discount_amount
    subtotal: float = raw_data.subtotal
    shipping_fee: float = raw_data.shipping_fee
    gst_amount: float = raw_data.gst_amount
    total_amount: float = raw_data.total_amount
    order_status: str = raw_data.order_status
    tracking_number: str = raw_data.tracking_number
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))
    orders_edited_record = query.first()

    if orders_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "subtotal": subtotal,
            "gst_amount": gst_amount,
            "coupon_code": coupon_code,
            "order_status": order_status,
            "shipping_fee": shipping_fee,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "shipping_city": shipping_city,
            "shipping_name": shipping_name,
            "updated_at_dt": updated_at_dt,
            "payment_method": payment_method,
            "payment_status": payment_status,
            "shipping_email": shipping_email,
            "shipping_phone": shipping_phone,
            "shipping_state": shipping_state,
            "discount_amount": discount_amount,
            "tracking_number": tracking_number,
            "shipping_address": shipping_address,
            "shipping_pincode": shipping_pincode,
            "razorpay_order_id": razorpay_order_id,
            "razorpay_payment_id": razorpay_payment_id,
        }.items():
            setattr(orders_edited_record, key, value)

        db.commit()

        db.refresh(orders_edited_record)

        orders_edited_record = (
            orders_edited_record.to_dict()
            if hasattr(orders_edited_record, "to_dict")
            else vars(orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_edited_record": orders_edited_record},
    }
    return res


async def get_product_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductTags)

    product_tags_all = query.all()
    product_tags_all = (
        [new_data.to_dict() for new_data in product_tags_all]
        if product_tags_all
        else product_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_all": product_tags_all},
    }
    return res


async def get_product_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductTags)
    query = query.filter(and_(models.ProductTags.id == id))

    product_tags_one = query.first()

    product_tags_one = (
        (
            product_tags_one.to_dict()
            if hasattr(product_tags_one, "to_dict")
            else vars(product_tags_one)
        )
        if product_tags_one
        else product_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_one": product_tags_one},
    }
    return res


async def post_product_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductTags,
):
    product_id: Union[int, float] = raw_data.product_id
    tag: str = raw_data.tag

    record_to_be_added = {"tag": tag, "product_id": product_id}
    new_product_tags = models.ProductTags(**record_to_be_added)
    db.add(new_product_tags)
    db.commit()
    db.refresh(new_product_tags)
    product_tags_inserted_record = new_product_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_inserted_record": product_tags_inserted_record},
    }
    return res


async def put_product_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductTagsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    tag: str = raw_data.tag

    query = db.query(models.ProductTags)
    query = query.filter(and_(models.ProductTags.id == id))
    product_tags_edited_record = query.first()

    if product_tags_edited_record:
        for key, value in {"id": id, "tag": tag, "product_id": product_id}.items():
            setattr(product_tags_edited_record, key, value)

        db.commit()

        db.refresh(product_tags_edited_record)

        product_tags_edited_record = (
            product_tags_edited_record.to_dict()
            if hasattr(product_tags_edited_record, "to_dict")
            else vars(product_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_edited_record": product_tags_edited_record},
    }
    return res


async def delete_contact_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactMessages)
    query = query.filter(and_(models.ContactMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        contact_messages_deleted = record_to_delete.to_dict()
    else:
        contact_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_deleted": contact_messages_deleted},
    }
    return res


async def get_recently_viewed(
    request: Request,
    db: Session,
):

    query = db.query(models.RecentlyViewed)

    recently_viewed_all = query.all()
    recently_viewed_all = (
        [new_data.to_dict() for new_data in recently_viewed_all]
        if recently_viewed_all
        else recently_viewed_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recently_viewed_all": recently_viewed_all},
    }
    return res


async def get_recently_viewed_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecentlyViewed)
    query = query.filter(and_(models.RecentlyViewed.id == id))

    recently_viewed_one = query.first()

    recently_viewed_one = (
        (
            recently_viewed_one.to_dict()
            if hasattr(recently_viewed_one, "to_dict")
            else vars(recently_viewed_one)
        )
        if recently_viewed_one
        else recently_viewed_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recently_viewed_one": recently_viewed_one},
    }
    return res


async def get_product_specifications(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductSpecifications)

    product_specifications_all = query.all()
    product_specifications_all = (
        [new_data.to_dict() for new_data in product_specifications_all]
        if product_specifications_all
        else product_specifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_specifications_all": product_specifications_all},
    }
    return res
