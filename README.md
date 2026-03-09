# 🥛 Milk Marketplace - Complete Dairy Platform

A comprehensive marketplace application for connecting customers with milk shops and dairy vendors. Similar to Paytm marketplace but dedicated to dairy products.

## 📱 Platform Overview

The platform serves three distinct user roles:

### 1. **Customer App**
- Browse nearby milk shops
- View shop details, ratings, and reviews
- Browse dairy products (milk, paneer, curd, butter, ghee)
- Add products to cart
- Place orders
- Track order status
- Subscribe to daily milk delivery
- Rate and review shops

### 2. **Vendor Dashboard**
- Register and create shop profile
- Manage product catalog
- Receive and process orders
- View daily subscriptions
- Track sales analytics
- Manage shop details and photos

### 3. **Admin Dashboard**
- Approve/reject vendor applications
- Monitor all platform activities
- View analytics (users, vendors, orders, revenue)
- Manage content moderation
- Handle customer support escalations

## 🏗️ Technical Stack

### Frontend (Mobile)
- **Framework**: React Native with Expo Router
- **Navigation**: Expo Router (file-based routing)
- **State Management**: Zustand + Context API
- **HTTP Client**: Axios
- **UI Components**: React Native core + Expo Vector Icons
- **Storage**: AsyncStorage
- **Maps**: React Native Maps, Expo Location
- **Media**: Expo Image Picker

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: MongoDB with Motor (async driver)
- **Authentication**: JWT + Phone OTP
- **API Style**: RESTful

## 📁 Project Structure

```
/app
├── backend/
│   ├── server.py          # Main FastAPI application with all routes
│   ├── .env              # Environment variables
│   └── requirements.txt  # Python dependencies
│
├── frontend/
│   ├── app/              # Expo Router file-based routing
│   │   ├── index.tsx     # Landing page (role selection)
│   │   ├── _layout.tsx   # Root layout with AuthProvider
│   │   ├── customer/     # Customer app screens
│   │   │   ├── auth.tsx
│   │   │   ├── home.tsx
│   │   │   ├── shop-detail.tsx
│   │   │   ├── cart.tsx
│   │   │   ├── orders.tsx
│   │   │   └── profile.tsx
│   │   ├── vendor/       # Vendor dashboard screens
│   │   │   ├── auth.tsx
│   │   │   ├── dashboard.tsx
│   │   │   ├── shop-setup.tsx
│   │   │   ├── products.tsx
│   │   │   └── orders.tsx
│   │   └── admin/        # Admin dashboard screens
│   │       ├── auth.tsx
│   │       ├── dashboard.tsx
│   │       ├── vendors.tsx
│   │       └── orders.tsx
│   ├── contexts/
│   │   └── AuthContext.tsx  # Authentication context
│   ├── services/
│   │   └── api.ts          # API service layer
│   └── package.json
│
└── README.md
```

## 🚀 Getting Started

### Prerequisites
- Node.js 18+ and Yarn
- Python 3.11+
- MongoDB running locally or remote instance
- Expo Go app on your mobile device (for testing)

### Environment Setup

#### Backend (.env)
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=milk_marketplace
JWT_SECRET=your-secret-key-change-in-production
```

#### Frontend (.env)
```env
EXPO_PUBLIC_BACKEND_URL=http://localhost
```

### Installation & Running

#### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --reload --host 0.0.0.0 --port 8001
```

#### Frontend
```bash
cd frontend
yarn install
yarn start
```

Scan the QR code with Expo Go app to test on your device.

## 🔐 Authentication Flow

The platform uses Phone OTP authentication:

1. User enters phone number
2. OTP is sent (currently hardcoded as "123456" for MVP)
3. User verifies OTP
4. JWT token is generated and stored
5. User is redirected to their respective dashboard

### Test Credentials
- **OTP for all users**: `123456`
- Create accounts with any phone number

## 📊 Database Schema

### Collections

#### users
```javascript
{
  _id: ObjectId,
  phone: String (unique),
  name: String,
  role: String, // "customer", "vendor", "admin"
  email: String (optional),
  avatar: String (optional),
  created_at: DateTime,
  updated_at: DateTime
}
```

#### shops
```javascript
{
  _id: ObjectId,
  name: String,
  description: String,
  address: String,
  location: {
    type: "Point",
    coordinates: [longitude, latitude]
  },
  vendor_id: String,
  phone: String,
  opening_hours: String,
  delivery_radius: Number, // in km
  photos: [String], // base64 images
  is_active: Boolean,
  is_approved: Boolean, // requires admin approval
  rating: Number,
  total_reviews: Number,
  created_at: DateTime
}
```

#### products
```javascript
{
  _id: ObjectId,
  name: String,
  description: String,
  category: String, // "milk", "paneer", "curd", "butter", "ghee"
  price: Number,
  unit: String, // "litre", "kg", "gm", "piece"
  image: String (optional), // base64
  shop_id: String,
  in_stock: Boolean,
  created_at: DateTime
}
```

#### orders
```javascript
{
  _id: ObjectId,
  order_number: String,
  customer_id: String,
  shop_id: String,
  items: [{
    product_id: String,
    product_name: String,
    quantity: Number,
    price: Number,
    total: Number
  }],
  subtotal: Number,
  delivery_fee: Number,
  total: Number,
  delivery_address: String,
  payment_method: String, // "cod", "upi", "card"
  payment_status: String, // "pending", "completed", "failed"
  order_status: String, // "placed", "confirmed", "out_for_delivery", "delivered", "cancelled"
  created_at: DateTime,
  updated_at: DateTime
}
```

#### subscriptions
```javascript
{
  _id: ObjectId,
  customer_id: String,
  shop_id: String,
  product_id: String,
  quantity: Number,
  start_date: DateTime,
  end_date: DateTime (optional),
  delivery_time: String,
  status: String, // "active", "paused", "cancelled"
  created_at: DateTime
}
```

#### reviews
```javascript
{
  _id: ObjectId,
  customer_id: String,
  customer_name: String,
  shop_id: String,
  order_id: String (optional),
  rating: Number, // 1-5
  comment: String,
  photos: [String], // base64
  created_at: DateTime
}
```

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/send-otp` - Send OTP to phone
- `POST /api/auth/verify-otp` - Verify OTP and get JWT token
- `GET /api/auth/me` - Get current user info

### Shops
- `GET /api/shops` - Get all approved shops (with optional location filters)
- `GET /api/shops/:id` - Get shop details
- `POST /api/shops` - Create shop (vendor only)
- `GET /api/vendor/shops` - Get vendor's shops

### Products
- `GET /api/products` - Get products (with filters: shop_id, category)
- `POST /api/products` - Create product (vendor only)
- `PUT /api/products/:id` - Update product (vendor only)
- `DELETE /api/products/:id` - Delete product (vendor only)

### Orders
- `POST /api/orders` - Create order (customer only)
- `GET /api/orders` - Get orders (role-based: customer sees their orders, vendor sees shop orders)
- `PATCH /api/orders/:id/status` - Update order status (vendor/admin)

### Reviews
- `POST /api/reviews` - Create review (customer only)
- `GET /api/shops/:id/reviews` - Get shop reviews

### Subscriptions
- `POST /api/subscriptions` - Create subscription (customer only)
- `GET /api/subscriptions` - Get subscriptions (customer/vendor)

### Admin
- `GET /api/admin/vendors` - Get all vendors
- `PATCH /api/admin/shops/:id/approve` - Approve/reject shop
- `GET /api/admin/analytics` - Get platform analytics

## 🎨 UI/UX Features

### Customer Experience
- Clean, intuitive interface
- Shop discovery with search
- Product browsing with categories
- Easy-to-use cart
- Order tracking
- Rating and review system

### Vendor Experience  
- Simple shop registration
- Product management dashboard
- Order notifications
- Sales analytics
- Shop performance metrics

### Admin Experience
- Platform overview dashboard
- Vendor approval workflow
- Analytics and insights
- Content moderation tools

## 🔒 Security Features

- JWT-based authentication
- Role-based access control
- Token expiration (7 days)
- Protected API endpoints
- Input validation with Pydantic

## 📈 Scalability Considerations

- **Async database operations** using Motor
- **Indexed queries** on frequently accessed fields
- **Geospatial indexing** for location-based shop discovery
- **Stateless authentication** with JWT
- **Modular architecture** for easy feature additions

## 🚧 Current Limitations (MVP)

1. **OTP Integration**: Currently using hardcoded OTP ("123456")
   - Production: Integrate Twilio or similar SMS service

2. **Payment Integration**: Payment methods defined but not integrated
   - Production: Integrate Razorpay/Stripe

3. **Image Storage**: Using base64 for images
   - Production: Integrate AWS S3 or Cloudinary

4. **Push Notifications**: Defined but not implemented
   - Production: Integrate Firebase Cloud Messaging

5. **Real-time Updates**: Currently using polling
   - Production: Add WebSocket support

## 🎯 Future Enhancements

### Phase 1 (Immediate)
- Complete cart checkout flow
- Order placement and tracking
- Vendor product management UI
- Admin shop approval interface

### Phase 2 (Short-term)
- Payment gateway integration (Razorpay)
- SMS OTP integration (Twilio)
- Image upload to cloud storage
- Push notifications

### Phase 3 (Long-term)
- Daily milk subscription automation
- Route optimization for delivery
- Promo codes and discounts
- Referral system
- Advanced analytics
- Multi-language support

## 🧪 Testing

### Manual Testing Flow

#### 1. Customer Flow
```bash
# 1. Open app → Select "Customer"
# 2. Enter phone number → Get OTP (123456)
# 3. Verify OTP → See shops list
# 4. Click shop → View products
# 5. Add to cart → View cart
# 6. Place order → Track status
```

#### 2. Vendor Flow
```bash
# 1. Open app → Select "Vendor"
# 2. Register with OTP
# 3. Create shop profile
# 4. Wait for admin approval
# 5. Add products
# 6. Manage orders
```

#### 3. Admin Flow  
```bash
# 1. Open app → Select "Admin"
# 2. Login with OTP
# 3. View pending vendor applications
# 4. Approve shops
# 5. Monitor platform analytics
```

### API Testing

Use the provided curl commands in the testing section or import into Postman.

## 📝 Sample API Calls

### Create a Customer
```bash
# Send OTP
curl -X POST http://localhost:8001/api/auth/send-otp \
  -H "Content-Type: application/json" \
  -d '{"phone":"9876543210"}'

# Verify OTP
curl -X POST http://localhost:8001/api/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"phone":"9876543210","otp":"123456","role":"customer","name":"John Doe"}'
```

### Create a Shop (Vendor)
```bash
curl -X POST http://localhost:8001/api/shops \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Fresh Dairy Shop",
    "address": "123 Main St, Bangalore",
    "location": {"type": "Point", "coordinates": [77.5946, 12.9716]},
    "phone": "9876543210",
    "opening_hours": "6:00 AM - 9:00 PM",
    "delivery_radius": 5.0
  }'
```

## 🤝 Contributing

This is an MVP. Key areas for contribution:
- Payment gateway integration
- Real-time notifications
- Image optimization
- UI/UX improvements
- Testing coverage

## 📄 License

MIT License - Feel free to use this project for learning or commercial purposes.

## 👥 Support

For issues or questions:
- Review the code comments
- Check MongoDB collections
- Review API logs
- Test with Postman/curl

## 🎉 Acknowledgments

- Built with React Native Expo for cross-platform mobile development
- FastAPI for modern, fast Python backend
- MongoDB for flexible NoSQL database
- Inspired by Paytm marketplace

---

**Built with ❤️ for the dairy industry**
