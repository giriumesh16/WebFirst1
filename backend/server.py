from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime, timedelta
import jwt
import random
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
SECRET_KEY = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# Security
security = HTTPBearer()

# Create the main app
app = FastAPI(title="Milk Marketplace API")
api_router = APIRouter(prefix="/api")

# ==================== MODELS ====================

class PyObjectId(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return str(v)

# Auth Models
class SendOTPRequest(BaseModel):
    phone: str

class VerifyOTPRequest(BaseModel):
    phone: str
    otp: str
    role: str = "customer"  # customer, vendor, admin
    name: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

# User Models
class UserBase(BaseModel):
    phone: str
    name: str
    role: str  # customer, vendor, admin
    email: Optional[str] = None
    avatar: Optional[str] = None

class UserInDB(UserBase):
    id: Optional[str] = Field(None, alias="_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Shop Models
class ShopLocation(BaseModel):
    type: str = "Point"
    coordinates: List[float]  # [longitude, latitude]

class ShopBase(BaseModel):
    name: str
    description: Optional[str] = None
    address: str
    location: ShopLocation
    phone: str
    opening_hours: Optional[str] = "6:00 AM - 9:00 PM"
    delivery_radius: float = 5.0  # in km
    photos: List[str] = []  # base64 images
    is_active: bool = True

class Shop(ShopBase):
    id: Optional[str] = Field(None, alias="_id")
    vendor_id: str
    is_approved: bool = False
    rating: float = 0.0
    total_reviews: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ShopCreate(ShopBase):
    pass

# Product Models
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: str  # milk, paneer, curd, butter, ghee
    price: float
    unit: str  # litre, kg, gm, piece
    image: Optional[str] = None  # base64
    shop_id: str
    in_stock: bool = True

class Product(ProductBase):
    id: Optional[str] = Field(None, alias="_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ProductCreate(ProductBase):
    pass

# Order Models
class OrderItem(BaseModel):
    product_id: str
    product_name: str
    quantity: float
    price: float
    total: float

class OrderBase(BaseModel):
    customer_id: str
    shop_id: str
    items: List[OrderItem]
    subtotal: float
    delivery_fee: float = 0.0
    total: float
    delivery_address: str
    payment_method: str  # cod, upi, card
    payment_status: str = "pending"  # pending, completed, failed
    order_status: str = "placed"  # placed, confirmed, out_for_delivery, delivered, cancelled

class Order(OrderBase):
    id: Optional[str] = Field(None, alias="_id")
    order_number: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class OrderCreate(OrderBase):
    pass

# Subscription Models
class SubscriptionBase(BaseModel):
    customer_id: str
    shop_id: str
    product_id: str
    quantity: float
    start_date: datetime
    end_date: Optional[datetime] = None
    delivery_time: str = "6:00 AM"
    status: str = "active"  # active, paused, cancelled

class Subscription(SubscriptionBase):
    id: Optional[str] = Field(None, alias="_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

class SubscriptionCreate(SubscriptionBase):
    pass

# Review Models
class ReviewBase(BaseModel):
    customer_id: str
    shop_id: str
    order_id: Optional[str] = None
    rating: int  # 1-5
    comment: Optional[str] = None
    photos: List[str] = []  # base64 images

class Review(ReviewBase):
    id: Optional[str] = Field(None, alias="_id")
    customer_name: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ReviewCreate(ReviewBase):
    pass

# ==================== HELPER FUNCTIONS ====================

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = verify_token(token)
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user["_id"] = str(user["_id"])
    return user

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/send-otp")
async def send_otp(request: SendOTPRequest):
    """Send OTP to phone (simulated for MVP)"""
    # In production, integrate with SMS service like Twilio
    otp = "123456"  # Simulated OTP
    
    # Store OTP in database with expiry
    await db.otps.update_one(
        {"phone": request.phone},
        {
            "$set": {
                "phone": request.phone,
                "otp": otp,
                "created_at": datetime.utcnow(),
                "expires_at": datetime.utcnow() + timedelta(minutes=5)
            }
        },
        upsert=True
    )
    
    return {"message": "OTP sent successfully", "otp": otp}  # Remove otp in production

@api_router.post("/auth/verify-otp", response_model=TokenResponse)
async def verify_otp(request: VerifyOTPRequest):
    """Verify OTP and return JWT token"""
    # Check OTP
    otp_record = await db.otps.find_one({"phone": request.phone})
    if not otp_record:
        raise HTTPException(status_code=400, detail="OTP not found")
    
    if otp_record["otp"] != request.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")
    
    if otp_record["expires_at"] < datetime.utcnow():
        raise HTTPException(status_code=400, detail="OTP expired")
    
    # Find or create user
    user = await db.users.find_one({"phone": request.phone})
    if not user:
        # Create new user
        user_data = {
            "phone": request.phone,
            "name": request.name or f"User_{request.phone[-4:]}",
            "role": request.role,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        result = await db.users.insert_one(user_data)
        user_data["_id"] = result.inserted_id
        user = user_data
    
    # Create token
    user["_id"] = str(user["_id"])
    token = create_access_token({"user_id": user["_id"], "role": user["role"]})
    
    # Delete OTP
    await db.otps.delete_one({"phone": request.phone})
    
    return TokenResponse(
        access_token=token,
        user=user
    )

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user info"""
    return current_user

# ==================== SHOP ROUTES ====================

@api_router.post("/shops", response_model=Shop)
async def create_shop(shop: ShopCreate, current_user: dict = Depends(get_current_user)):
    """Create a new shop (vendor only)"""
    if current_user["role"] != "vendor":
        raise HTTPException(status_code=403, detail="Only vendors can create shops")
    
    shop_dict = shop.dict()
    # Override vendor_id with authenticated user's ID
    shop_dict["vendor_id"] = current_user["_id"]
    shop_dict["created_at"] = datetime.utcnow()
    shop_dict["rating"] = 0.0
    shop_dict["total_reviews"] = 0
    shop_dict["is_approved"] = False  # Requires admin approval
    
    result = await db.shops.insert_one(shop_dict)
    shop_dict["_id"] = str(result.inserted_id)
    
    return Shop(**shop_dict)

@api_router.get("/shops", response_model=List[Shop])
async def get_shops(lat: Optional[float] = None, lng: Optional[float] = None, radius: float = 10.0):
    """Get all shops (with optional location filtering)"""
    query = {"is_active": True, "is_approved": True}
    
    if lat and lng:
        # Geospatial query
        query["location"] = {
            "$near": {
                "$geometry": {
                    "type": "Point",
                    "coordinates": [lng, lat]
                },
                "$maxDistance": radius * 1000  # Convert km to meters
            }
        }
    
    shops = await db.shops.find(query).to_list(100)
    for shop in shops:
        shop["_id"] = str(shop["_id"])
    
    return [Shop(**shop) for shop in shops]

@api_router.get("/shops/{shop_id}", response_model=Shop)
async def get_shop(shop_id: str):
    """Get shop by ID"""
    if not ObjectId.is_valid(shop_id):
        raise HTTPException(status_code=400, detail="Invalid shop ID")
    
    shop = await db.shops.find_one({"_id": ObjectId(shop_id)})
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    
    shop["_id"] = str(shop["_id"])
    return Shop(**shop)

@api_router.get("/vendor/shops", response_model=List[Shop])
async def get_vendor_shops(current_user: dict = Depends(get_current_user)):
    """Get shops owned by current vendor"""
    if current_user["role"] != "vendor":
        raise HTTPException(status_code=403, detail="Only vendors can access this")
    
    shops = await db.shops.find({"vendor_id": current_user["_id"]}).to_list(100)
    for shop in shops:
        shop["_id"] = str(shop["_id"])
    
    return [Shop(**shop) for shop in shops]

# ==================== PRODUCT ROUTES ====================

@api_router.post("/products", response_model=Product)
async def create_product(product: ProductCreate, current_user: dict = Depends(get_current_user)):
    """Create a new product (vendor only)"""
    if current_user["role"] != "vendor":
        raise HTTPException(status_code=403, detail="Only vendors can create products")
    
    # Verify shop ownership
    shop = await db.shops.find_one({"_id": ObjectId(product.shop_id)})
    if not shop or shop["vendor_id"] != current_user["_id"]:
        raise HTTPException(status_code=403, detail="You don't own this shop")
    
    product_dict = product.dict()
    product_dict["created_at"] = datetime.utcnow()
    
    result = await db.products.insert_one(product_dict)
    product_dict["_id"] = str(result.inserted_id)
    
    return Product(**product_dict)

@api_router.get("/products", response_model=List[Product])
async def get_products(shop_id: Optional[str] = None, category: Optional[str] = None):
    """Get all products with filters"""
    query = {"in_stock": True}
    
    if shop_id:
        query["shop_id"] = shop_id
    if category:
        query["category"] = category
    
    products = await db.products.find(query).to_list(1000)
    for product in products:
        product["_id"] = str(product["_id"])
    
    return [Product(**product) for product in products]

@api_router.put("/products/{product_id}", response_model=Product)
async def update_product(product_id: str, product_update: ProductCreate, current_user: dict = Depends(get_current_user)):
    """Update product (vendor only)"""
    if current_user["role"] != "vendor":
        raise HTTPException(status_code=403, detail="Only vendors can update products")
    
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="Invalid product ID")
    
    # Verify ownership
    product = await db.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    shop = await db.shops.find_one({"_id": ObjectId(product["shop_id"])})
    if not shop or shop["vendor_id"] != current_user["_id"]:
        raise HTTPException(status_code=403, detail="You don't own this product")
    
    # Update product
    update_dict = product_update.dict()
    await db.products.update_one({"_id": ObjectId(product_id)}, {"$set": update_dict})
    
    product = await db.products.find_one({"_id": ObjectId(product_id)})
    product["_id"] = str(product["_id"])
    
    return Product(**product)

@api_router.delete("/products/{product_id}")
async def delete_product(product_id: str, current_user: dict = Depends(get_current_user)):
    """Delete product (vendor only)"""
    if current_user["role"] != "vendor":
        raise HTTPException(status_code=403, detail="Only vendors can delete products")
    
    if not ObjectId.is_valid(product_id):
        raise HTTPException(status_code=400, detail="Invalid product ID")
    
    # Verify ownership
    product = await db.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    shop = await db.shops.find_one({"_id": ObjectId(product["shop_id"])})
    if not shop or shop["vendor_id"] != current_user["_id"]:
        raise HTTPException(status_code=403, detail="You don't own this product")
    
    await db.products.delete_one({"_id": ObjectId(product_id)})
    return {"message": "Product deleted successfully"}

# ==================== ORDER ROUTES ====================

@api_router.post("/orders", response_model=Order)
async def create_order(order: OrderCreate, current_user: dict = Depends(get_current_user)):
    """Create a new order (customer only)"""
    if current_user["role"] != "customer":
        raise HTTPException(status_code=403, detail="Only customers can create orders")
    
    order_dict = order.dict()
    order_dict["customer_id"] = current_user["_id"]
    order_dict["order_number"] = f"ORD{random.randint(100000, 999999)}"
    order_dict["created_at"] = datetime.utcnow()
    order_dict["updated_at"] = datetime.utcnow()
    
    result = await db.orders.insert_one(order_dict)
    order_dict["_id"] = str(result.inserted_id)
    
    return Order(**order_dict)

@api_router.get("/orders", response_model=List[Order])
async def get_orders(current_user: dict = Depends(get_current_user)):
    """Get orders based on user role"""
    if current_user["role"] == "customer":
        query = {"customer_id": current_user["_id"]}
    elif current_user["role"] == "vendor":
        # Get orders for vendor's shops
        shops = await db.shops.find({"vendor_id": current_user["_id"]}).to_list(100)
        shop_ids = [str(shop["_id"]) for shop in shops]
        query = {"shop_id": {"$in": shop_ids}}
    elif current_user["role"] == "admin":
        query = {}
    else:
        raise HTTPException(status_code=403, detail="Invalid role")
    
    orders = await db.orders.find(query).sort("created_at", -1).to_list(1000)
    for order in orders:
        order["_id"] = str(order["_id"])
    
    return [Order(**order) for order in orders]

@api_router.patch("/orders/{order_id}/status")
async def update_order_status(order_id: str, status: str, current_user: dict = Depends(get_current_user)):
    """Update order status (vendor/admin only)"""
    if current_user["role"] not in ["vendor", "admin"]:
        raise HTTPException(status_code=403, detail="Only vendors/admins can update order status")
    
    if not ObjectId.is_valid(order_id):
        raise HTTPException(status_code=400, detail="Invalid order ID")
    
    # Verify vendor ownership if vendor
    if current_user["role"] == "vendor":
        order = await db.orders.find_one({"_id": ObjectId(order_id)})
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        shop = await db.shops.find_one({"_id": ObjectId(order["shop_id"])})
        if not shop or shop["vendor_id"] != current_user["_id"]:
            raise HTTPException(status_code=403, detail="You don't own this order")
    
    await db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": {"order_status": status, "updated_at": datetime.utcnow()}}
    )
    
    return {"message": "Order status updated successfully"}

# ==================== REVIEW ROUTES ====================

@api_router.post("/reviews", response_model=Review)
async def create_review(review: ReviewCreate, current_user: dict = Depends(get_current_user)):
    """Create a new review (customer only)"""
    if current_user["role"] != "customer":
        raise HTTPException(status_code=403, detail="Only customers can create reviews")
    
    review_dict = review.dict()
    review_dict["customer_id"] = current_user["_id"]
    review_dict["customer_name"] = current_user["name"]
    review_dict["created_at"] = datetime.utcnow()
    
    result = await db.reviews.insert_one(review_dict)
    review_dict["_id"] = str(result.inserted_id)
    
    # Update shop rating
    await update_shop_rating(review.shop_id)
    
    return Review(**review_dict)

@api_router.get("/shops/{shop_id}/reviews", response_model=List[Review])
async def get_shop_reviews(shop_id: str):
    """Get reviews for a shop"""
    reviews = await db.reviews.find({"shop_id": shop_id}).sort("created_at", -1).to_list(100)
    for review in reviews:
        review["_id"] = str(review["_id"])
    
    return [Review(**review) for review in reviews]

async def update_shop_rating(shop_id: str):
    """Update shop rating based on reviews"""
    reviews = await db.reviews.find({"shop_id": shop_id}).to_list(1000)
    if reviews:
        avg_rating = sum(r["rating"] for r in reviews) / len(reviews)
        await db.shops.update_one(
            {"_id": ObjectId(shop_id)},
            {"$set": {"rating": round(avg_rating, 1), "total_reviews": len(reviews)}}
        )

# ==================== SUBSCRIPTION ROUTES ====================

@api_router.post("/subscriptions", response_model=Subscription)
async def create_subscription(subscription: SubscriptionCreate, current_user: dict = Depends(get_current_user)):
    """Create a new subscription (customer only)"""
    if current_user["role"] != "customer":
        raise HTTPException(status_code=403, detail="Only customers can create subscriptions")
    
    subscription_dict = subscription.dict()
    subscription_dict["customer_id"] = current_user["_id"]
    subscription_dict["created_at"] = datetime.utcnow()
    
    result = await db.subscriptions.insert_one(subscription_dict)
    subscription_dict["_id"] = str(result.inserted_id)
    
    return Subscription(**subscription_dict)

@api_router.get("/subscriptions", response_model=List[Subscription])
async def get_subscriptions(current_user: dict = Depends(get_current_user)):
    """Get subscriptions based on user role"""
    if current_user["role"] == "customer":
        query = {"customer_id": current_user["_id"]}
    elif current_user["role"] == "vendor":
        shops = await db.shops.find({"vendor_id": current_user["_id"]}).to_list(100)
        shop_ids = [str(shop["_id"]) for shop in shops]
        query = {"shop_id": {"$in": shop_ids}}
    else:
        raise HTTPException(status_code=403, detail="Invalid role")
    
    subscriptions = await db.subscriptions.find(query).to_list(1000)
    for subscription in subscriptions:
        subscription["_id"] = str(subscription["_id"])
    
    return [Subscription(**subscription) for subscription in subscriptions]

# ==================== ADMIN ROUTES ====================

@api_router.get("/admin/vendors")
async def get_all_vendors(current_user: dict = Depends(get_current_user)):
    """Get all vendors (admin only)"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    
    vendors = await db.users.find({"role": "vendor"}).to_list(1000)
    for vendor in vendors:
        vendor["_id"] = str(vendor["_id"])
        # Get vendor's shops
        shops = await db.shops.find({"vendor_id": vendor["_id"]}).to_list(100)
        vendor["shops"] = len(shops)
    
    return vendors

@api_router.patch("/admin/shops/{shop_id}/approve")
async def approve_shop(shop_id: str, approved: bool, current_user: dict = Depends(get_current_user)):
    """Approve or reject shop (admin only)"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    
    if not ObjectId.is_valid(shop_id):
        raise HTTPException(status_code=400, detail="Invalid shop ID")
    
    await db.shops.update_one(
        {"_id": ObjectId(shop_id)},
        {"$set": {"is_approved": approved}}
    )
    
    return {"message": f"Shop {'approved' if approved else 'rejected'} successfully"}

@api_router.get("/admin/analytics")
async def get_analytics(current_user: dict = Depends(get_current_user)):
    """Get platform analytics (admin only)"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    
    total_users = await db.users.count_documents({"role": "customer"})
    total_vendors = await db.users.count_documents({"role": "vendor"})
    total_shops = await db.shops.count_documents({})
    total_orders = await db.orders.count_documents({})
    
    # Calculate total revenue
    orders = await db.orders.find({"payment_status": "completed"}).to_list(10000)
    total_revenue = sum(order.get("total", 0) for order in orders)
    
    return {
        "total_users": total_users,
        "total_vendors": total_vendors,
        "total_shops": total_shops,
        "total_orders": total_orders,
        "total_revenue": total_revenue
    }

# ==================== ROOT ROUTES ====================

@api_router.get("/")
async def root():
    return {"message": "Milk Marketplace API", "version": "1.0.0"}

@api_router.get("/health")
async def health():
    return {"status": "healthy"}

# Include router
app.include_router(api_router)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup():
    # Create indexes
    await db.shops.create_index([("location", "2dsphere")])
    await db.users.create_index("phone", unique=True)
    logger.info("Database indexes created")

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
