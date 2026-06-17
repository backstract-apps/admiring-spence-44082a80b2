from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BlogCategories(BaseModel):
    name: str
    slug: str
    created_at_dt: Optional[Any]=None


class ReadBlogCategories(BaseModel):
    name: str
    slug: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BlogPosts(BaseModel):
    blog_category_id: int
    author_user_id: int
    title: str
    slug: str
    excerpt: Optional[str]=None
    body: str
    cover_image_url: Optional[str]=None
    is_published: int
    meta_title: Optional[str]=None
    meta_description: Optional[str]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBlogPosts(BaseModel):
    blog_category_id: int
    author_user_id: int
    title: str
    slug: str
    excerpt: Optional[str]=None
    body: str
    cover_image_url: Optional[str]=None
    is_published: int
    meta_title: Optional[str]=None
    meta_description: Optional[str]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BrandPartners(BaseModel):
    name: str
    logo_url: str
    website_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadBrandPartners(BaseModel):
    name: str
    logo_url: str
    website_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CartItems(BaseModel):
    user_id: int
    product_id: int
    quantity: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCartItems(BaseModel):
    user_id: int
    product_id: int
    quantity: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Categories(BaseModel):
    name: str
    slug: str
    icon_url: Optional[str]=None
    description: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    name: str
    slug: str
    icon_url: Optional[str]=None
    description: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ContactMessages(BaseModel):
    name: str
    email: str
    phone: Optional[str]=None
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadContactMessages(BaseModel):
    name: str
    email: str
    phone: Optional[str]=None
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Coupons(BaseModel):
    code: str
    description: Optional[str]=None
    discount_type: str
    discount_value: float
    min_order_amount: Optional[float]=None
    max_discount_amount: Optional[float]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    is_active: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadCoupons(BaseModel):
    code: str
    description: Optional[str]=None
    discount_type: str
    discount_value: float
    min_order_amount: Optional[float]=None
    max_discount_amount: Optional[float]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    is_active: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HeroBanners(BaseModel):
    title: str
    subtitle: Optional[str]=None
    image_url: str
    cta_label: Optional[str]=None
    cta_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadHeroBanners(BaseModel):
    title: str
    subtitle: Optional[str]=None
    image_url: str
    cta_label: Optional[str]=None
    cta_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NewsletterSubscribers(BaseModel):
    email: str
    is_active: int
    subscribed_at_dt: Optional[Any]=None
    unsubscribed_at_dt: Optional[Any]=None


class ReadNewsletterSubscribers(BaseModel):
    email: str
    is_active: int
    subscribed_at_dt: Optional[Any]=None
    unsubscribed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    title: str
    body: Optional[str]=None
    type: Optional[str]=None
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    title: str
    body: Optional[str]=None
    type: Optional[str]=None
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OrderItems(BaseModel):
    order_id: int
    product_id: int
    product_name: str
    product_image_url: Optional[str]=None
    quantity: int
    unit_price: float
    discount_percent: Optional[float]=None
    line_total: float


class ReadOrderItems(BaseModel):
    order_id: int
    product_id: int
    product_name: str
    product_image_url: Optional[str]=None
    quantity: int
    unit_price: float
    discount_percent: Optional[float]=None
    line_total: float
    class Config:
        from_attributes = True


class OrderStatusHistory(BaseModel):
    order_id: int
    status: str
    note: Optional[str]=None
    changed_at_dt: Optional[Any]=None


class ReadOrderStatusHistory(BaseModel):
    order_id: int
    status: str
    note: Optional[str]=None
    changed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Orders(BaseModel):
    user_id: int
    shipping_name: str
    shipping_phone: str
    shipping_email: Optional[str]=None
    shipping_address: str
    shipping_city: str
    shipping_state: str
    shipping_pincode: str
    payment_method: str
    payment_status: str
    razorpay_order_id: Optional[str]=None
    razorpay_payment_id: Optional[str]=None
    coupon_code: Optional[str]=None
    discount_amount: Optional[float]=None
    subtotal: float
    shipping_fee: Optional[float]=None
    gst_amount: Optional[float]=None
    total_amount: float
    order_status: str
    tracking_number: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOrders(BaseModel):
    user_id: int
    shipping_name: str
    shipping_phone: str
    shipping_email: Optional[str]=None
    shipping_address: str
    shipping_city: str
    shipping_state: str
    shipping_pincode: str
    payment_method: str
    payment_status: str
    razorpay_order_id: Optional[str]=None
    razorpay_payment_id: Optional[str]=None
    coupon_code: Optional[str]=None
    discount_amount: Optional[float]=None
    subtotal: float
    shipping_fee: Optional[float]=None
    gst_amount: Optional[float]=None
    total_amount: float
    order_status: str
    tracking_number: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductImages(BaseModel):
    product_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    is_primary: int
    created_at_dt: Optional[Any]=None


class ReadProductImages(BaseModel):
    product_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    is_primary: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductReviews(BaseModel):
    product_id: int
    user_id: int
    rating: int
    title: Optional[str]=None
    body: Optional[str]=None
    is_approved: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProductReviews(BaseModel):
    product_id: int
    user_id: int
    rating: int
    title: Optional[str]=None
    body: Optional[str]=None
    is_approved: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductSpecifications(BaseModel):
    product_id: int
    spec_key: str
    spec_value: str
    sort_order: Optional[Union[int, float]]=None


class ReadProductSpecifications(BaseModel):
    product_id: int
    spec_key: str
    spec_value: str
    sort_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class ProductTags(BaseModel):
    product_id: int
    tag: str


class ReadProductTags(BaseModel):
    product_id: int
    tag: str
    class Config:
        from_attributes = True


class Products(BaseModel):
    category_id: int
    name: str
    slug: str
    description: Optional[str]=None
    brand: Optional[str]=None
    sku: Optional[str]=None
    price: float
    discount_percent: Optional[float]=None
    final_price: float
    stock: int
    average_rating: Optional[float]=None
    review_count: Optional[Union[int, float]]=None
    is_featured: int
    is_best_seller: int
    is_new_arrival: int
    is_active: int
    meta_title: Optional[str]=None
    meta_description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    category_id: int
    name: str
    slug: str
    description: Optional[str]=None
    brand: Optional[str]=None
    sku: Optional[str]=None
    price: float
    discount_percent: Optional[float]=None
    final_price: float
    stock: int
    average_rating: Optional[float]=None
    review_count: Optional[Union[int, float]]=None
    is_featured: int
    is_best_seller: int
    is_new_arrival: int
    is_active: int
    meta_title: Optional[str]=None
    meta_description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RecentlyViewed(BaseModel):
    user_id: int
    product_id: int
    viewed_at_dt: Optional[Any]=None


class ReadRecentlyViewed(BaseModel):
    user_id: int
    product_id: int
    viewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserAddresses(BaseModel):
    user_id: int
    label: Optional[str]=None
    full_name: str
    phone: str
    address_line: str
    city: str
    state: str
    pincode: str
    is_default: int
    created_at_dt: Optional[Any]=None


class ReadUserAddresses(BaseModel):
    user_id: int
    label: Optional[str]=None
    full_name: str
    phone: str
    address_line: str
    city: str
    state: str
    pincode: str
    is_default: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    google_id: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    google_id: Optional[str]=None
    updated_at_dt: Optional[Any]=None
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


class Wishlists(BaseModel):
    user_id: int
    product_id: int
    created_at_dt: Optional[Any]=None


class ReadWishlists(BaseModel):
    user_id: int
    product_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostCoupons(BaseModel):
    code: str = Field(..., max_length=50)
    description: Optional[str]=None
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    min_order_amount: Optional[Any]=None
    max_discount_amount: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    is_active: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserAddresses(BaseModel):
    user_id: Union[int, float] = Field(...)
    label: Optional[str]=None
    full_name: str = Field(..., max_length=150)
    phone: str = Field(..., max_length=20)
    address_line: str = Field(..., max_length=100)
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    pincode: str = Field(..., max_length=10)
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserAddressesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    label: Optional[str]=None
    full_name: str = Field(..., max_length=150)
    phone: str = Field(..., max_length=20)
    address_line: str = Field(..., max_length=100)
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    pincode: str = Field(..., max_length=10)
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProducts(BaseModel):
    category_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    description: Optional[str]=None
    brand: Optional[str]=None
    sku: Optional[str]=None
    price: Any = Field(...)
    discount_percent: Optional[Any]=None
    final_price: Any = Field(...)
    stock: Union[int, float] = Field(...)
    average_rating: Optional[Any]=None
    review_count: Optional[Union[int, float]]=None
    is_featured: Union[int, float] = Field(...)
    is_best_seller: Union[int, float] = Field(...)
    is_new_arrival: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    meta_title: Optional[str]=None
    meta_description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    category_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    description: Optional[str]=None
    brand: Optional[str]=None
    sku: Optional[str]=None
    price: Any = Field(...)
    discount_percent: Optional[Any]=None
    final_price: Any = Field(...)
    stock: Union[int, float] = Field(...)
    average_rating: Optional[Any]=None
    review_count: Optional[Union[int, float]]=None
    is_featured: Union[int, float] = Field(...)
    is_best_seller: Union[int, float] = Field(...)
    is_new_arrival: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    meta_title: Optional[str]=None
    meta_description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductSpecifications(BaseModel):
    product_id: Union[int, float] = Field(...)
    spec_key: str = Field(..., max_length=100)
    spec_value: str = Field(..., max_length=255)
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutProductSpecificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    spec_key: str = Field(..., max_length=100)
    spec_value: str = Field(..., max_length=255)
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutCouponsId(BaseModel):
    id: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    description: Optional[str]=None
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    min_order_amount: Optional[Any]=None
    max_discount_amount: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    is_active: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHeroBanners(BaseModel):
    title: str = Field(..., max_length=255)
    subtitle: Optional[str]=None
    image_url: str = Field(..., max_length=500)
    cta_label: Optional[str]=None
    cta_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHeroBannersId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    subtitle: Optional[str]=None
    image_url: str = Field(..., max_length=500)
    cta_label: Optional[str]=None
    cta_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecentlyViewed(BaseModel):
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    viewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecentlyViewedId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    viewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrderStatusHistory(BaseModel):
    order_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=50)
    note: Optional[str]=None
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrderStatusHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=50)
    note: Optional[str]=None
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductReviews(BaseModel):
    product_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    title: Optional[str]=None
    body: Optional[str]=None
    is_approved: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    title: Optional[str]=None
    body: Optional[str]=None
    is_approved: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    google_id: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    avatar_url: Optional[str]=None
    google_id: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWishlists(BaseModel):
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWishlistsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCartItems(BaseModel):
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBlogPosts(BaseModel):
    blog_category_id: Union[int, float] = Field(...)
    author_user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    excerpt: Optional[str]=None
    body: str = Field(..., max_length=100)
    cover_image_url: Optional[str]=None
    is_published: Union[int, float] = Field(...)
    meta_title: Optional[str]=None
    meta_description: Optional[str]=None
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBlogPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    blog_category_id: Union[int, float] = Field(...)
    author_user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    excerpt: Optional[str]=None
    body: str = Field(..., max_length=100)
    cover_image_url: Optional[str]=None
    is_published: Union[int, float] = Field(...)
    meta_title: Optional[str]=None
    meta_description: Optional[str]=None
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBrandPartners(BaseModel):
    name: str = Field(..., max_length=100)
    logo_url: str = Field(..., max_length=500)
    website_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBrandPartnersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    logo_url: str = Field(..., max_length=500)
    website_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    description: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBlogCategories(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNewsletterSubscribers(BaseModel):
    email: str = Field(..., max_length=255)
    is_active: Union[int, float] = Field(...)
    subscribed_at_dt: Optional[str]=None
    unsubscribed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrderItems(BaseModel):
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    product_name: str = Field(..., max_length=255)
    product_image_url: Optional[str]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    discount_percent: Optional[Any]=None
    line_total: Any = Field(...)

    class Config:
        from_attributes = True



class PutOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    product_name: str = Field(..., max_length=255)
    product_image_url: Optional[str]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    discount_percent: Optional[Any]=None
    line_total: Any = Field(...)

    class Config:
        from_attributes = True



class PutNewsletterSubscribersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    is_active: Union[int, float] = Field(...)
    subscribed_at_dt: Optional[str]=None
    unsubscribed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBlogCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCartItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    description: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductImages(BaseModel):
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    is_primary: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    is_primary: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    type: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    type: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContactMessages(BaseModel):
    name: str = Field(..., max_length=150)
    email: str = Field(..., max_length=255)
    phone: Optional[str]=None
    message: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContactMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=150)
    email: str = Field(..., max_length=255)
    phone: Optional[str]=None
    message: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrders(BaseModel):
    user_id: Union[int, float] = Field(...)
    shipping_name: str = Field(..., max_length=150)
    shipping_phone: str = Field(..., max_length=20)
    shipping_email: Optional[str]=None
    shipping_address: str = Field(..., max_length=100)
    shipping_city: str = Field(..., max_length=100)
    shipping_state: str = Field(..., max_length=100)
    shipping_pincode: str = Field(..., max_length=10)
    payment_method: str = Field(..., max_length=50)
    payment_status: str = Field(..., max_length=30)
    razorpay_order_id: Optional[str]=None
    razorpay_payment_id: Optional[str]=None
    coupon_code: Optional[str]=None
    discount_amount: Optional[Any]=None
    subtotal: Any = Field(...)
    shipping_fee: Optional[Any]=None
    gst_amount: Optional[Any]=None
    total_amount: Any = Field(...)
    order_status: str = Field(..., max_length=50)
    tracking_number: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    shipping_name: str = Field(..., max_length=150)
    shipping_phone: str = Field(..., max_length=20)
    shipping_email: Optional[str]=None
    shipping_address: str = Field(..., max_length=100)
    shipping_city: str = Field(..., max_length=100)
    shipping_state: str = Field(..., max_length=100)
    shipping_pincode: str = Field(..., max_length=10)
    payment_method: str = Field(..., max_length=50)
    payment_status: str = Field(..., max_length=30)
    razorpay_order_id: Optional[str]=None
    razorpay_payment_id: Optional[str]=None
    coupon_code: Optional[str]=None
    discount_amount: Optional[Any]=None
    subtotal: Any = Field(...)
    shipping_fee: Optional[Any]=None
    gst_amount: Optional[Any]=None
    total_amount: Any = Field(...)
    order_status: str = Field(..., max_length=50)
    tracking_number: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductTags(BaseModel):
    product_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutProductTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductSpecificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_specifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHeroBannersIdQueryParams(BaseModel):
    """Query parameter validation for get_hero_banners_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCouponsIdQueryParams(BaseModel):
    """Query parameter validation for delete_coupons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductSpecificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_specifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHeroBannersIdQueryParams(BaseModel):
    """Query parameter validation for delete_hero_banners_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecentlyViewedIdQueryParams(BaseModel):
    """Query parameter validation for delete_recently_viewed_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderStatusHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_order_status_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrderStatusHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_status_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBlogPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_blog_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for get_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCouponsIdQueryParams(BaseModel):
    """Query parameter validation for get_coupons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBlogPostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_blog_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBrandPartnersIdQueryParams(BaseModel):
    """Query parameter validation for get_brand_partners_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBrandPartnersIdQueryParams(BaseModel):
    """Query parameter validation for delete_brand_partners_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBlogCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_blog_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNewsletterSubscribersIdQueryParams(BaseModel):
    """Query parameter validation for get_newsletter_subscribers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNewsletterSubscribersIdQueryParams(BaseModel):
    """Query parameter validation for delete_newsletter_subscribers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBlogCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_blog_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContactMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_contact_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContactMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_contact_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecentlyViewedIdQueryParams(BaseModel):
    """Query parameter validation for get_recently_viewed_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
