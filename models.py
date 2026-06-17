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




class BlogCategories(Base):
    __tablename__ = "blog_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    slug = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BlogPosts(Base):
    __tablename__ = "blog_posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    blog_category_id = Column(Integer)
    author_user_id = Column(Integer)
    title = Column(String)
    slug = Column(String)
    excerpt = Column(String, nullable=True)
    body = Column(String)
    cover_image_url = Column(String, nullable=True)
    is_published = Column(Integer)
    meta_title = Column(String, nullable=True)
    meta_description = Column(String, nullable=True)
    published_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BrandPartners(Base):
    __tablename__ = "brand_partners"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    logo_url = Column(String)
    website_url = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CartItems(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    product_id = Column(Integer)
    quantity = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Categories(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    slug = Column(String)
    icon_url = Column(String, nullable=True)
    description = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ContactMessages(Base):
    __tablename__ = "contact_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    email = Column(String)
    phone = Column(String, nullable=True)
    message = Column(String)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Coupons(Base):
    __tablename__ = "coupons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String)
    description = Column(String, nullable=True)
    discount_type = Column(String)
    discount_value = Column(Float)
    min_order_amount = Column(Float, nullable=True)
    max_discount_amount = Column(Float, nullable=True)
    usage_limit = Column(Integer, nullable=True)
    used_count = Column(Integer, nullable=True)
    is_active = Column(Integer)
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class HeroBanners(Base):
    __tablename__ = "hero_banners"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    subtitle = Column(String, nullable=True)
    image_url = Column(String)
    cta_label = Column(String, nullable=True)
    cta_url = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NewsletterSubscribers(Base):
    __tablename__ = "newsletter_subscribers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    is_active = Column(Integer)
    subscribed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    unsubscribed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    body = Column(String, nullable=True)
    type = Column(String, nullable=True)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OrderItems(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    product_id = Column(Integer)
    product_name = Column(String)
    product_image_url = Column(String, nullable=True)
    quantity = Column(Integer)
    unit_price = Column(Float)
    discount_percent = Column(Float, nullable=True)
    line_total = Column(Float)


class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    status = Column(String)
    note = Column(String, nullable=True)
    changed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Orders(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    shipping_name = Column(String)
    shipping_phone = Column(String)
    shipping_email = Column(String, nullable=True)
    shipping_address = Column(String)
    shipping_city = Column(String)
    shipping_state = Column(String)
    shipping_pincode = Column(String)
    payment_method = Column(String)
    payment_status = Column(String)
    razorpay_order_id = Column(String, nullable=True)
    razorpay_payment_id = Column(String, nullable=True)
    coupon_code = Column(String, nullable=True)
    discount_amount = Column(Float, nullable=True)
    subtotal = Column(Float)
    shipping_fee = Column(Float, nullable=True)
    gst_amount = Column(Float, nullable=True)
    total_amount = Column(Float)
    order_status = Column(String)
    tracking_number = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProductImages(Base):
    __tablename__ = "product_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    image_url = Column(String)
    sort_order = Column(Integer, nullable=True)
    is_primary = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProductReviews(Base):
    __tablename__ = "product_reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    user_id = Column(Integer)
    rating = Column(Integer)
    title = Column(String, nullable=True)
    body = Column(String, nullable=True)
    is_approved = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProductSpecifications(Base):
    __tablename__ = "product_specifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    spec_key = Column(String)
    spec_value = Column(String)
    sort_order = Column(Integer, nullable=True)


class ProductTags(Base):
    __tablename__ = "product_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer)
    tag = Column(String)


class Products(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer)
    name = Column(String)
    slug = Column(String)
    description = Column(String, nullable=True)
    brand = Column(String, nullable=True)
    sku = Column(String, nullable=True)
    price = Column(Float)
    discount_percent = Column(Float, nullable=True)
    final_price = Column(Float)
    stock = Column(Integer)
    average_rating = Column(Float, nullable=True)
    review_count = Column(Integer, nullable=True)
    is_featured = Column(Integer)
    is_best_seller = Column(Integer)
    is_new_arrival = Column(Integer)
    is_active = Column(Integer)
    meta_title = Column(String, nullable=True)
    meta_description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RecentlyViewed(Base):
    __tablename__ = "recently_viewed"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    product_id = Column(Integer)
    viewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserAddresses(Base):
    __tablename__ = "user_addresses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    label = Column(String, nullable=True)
    full_name = Column(String)
    phone = Column(String)
    address_line = Column(String)
    city = Column(String)
    state = Column(String)
    pincode = Column(String)
    is_default = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    google_id = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Wishlists(Base):
    __tablename__ = "wishlists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    product_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


