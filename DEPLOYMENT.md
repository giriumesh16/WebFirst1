# Deployment Guide - Milk Marketplace

## 🌐 Preview URLs

- **Frontend (Mobile App)**: https://fresh-milk-hub-14.preview.emergentagent.com
- **Backend API**: https://fresh-milk-hub-14.preview.emergentagent.com/api

## 📱 Testing the App

### Method 1: Expo Go App (Recommended)
1. Install **Expo Go** from App Store (iOS) or Play Store (Android)
2. Visit the frontend URL on your mobile browser
3. Scan the QR code with Expo Go app
4. App will load on your device

### Method 2: Web Preview
1. Visit the frontend URL in any browser
2. The app will load in web mode
3. Note: Some mobile-specific features may not work in web

## 🧪 Test Credentials

### OTP for All Users
- **OTP Code**: `123456` (hardcoded for MVP testing)

### Test User Flows

#### 1. Customer Account
```
Phone: Any 10-digit number (e.g., 9876543210)
OTP: 123456
Name: Any name
Role: Customer
```

**What to test:**
- Browse shops
- View shop details and products
- Add products to cart
- View orders
- Update profile

#### 2. Vendor Account
```
Phone: Different 10-digit number (e.g., 9988776655)
OTP: 123456
Name: Your shop name
Role: Vendor
```

**What to test:**
- Create shop profile
- Add products
- View dashboard
- Check analytics

#### 3. Admin Account
```
Phone: Another 10-digit number (e.g., 1111111111)
OTP: 123456
Name: Admin name
Role: Admin
```

**What to test:**
- Approve vendor shops
- View platform analytics
- Manage vendors

## 🗄️ Database

The app uses MongoDB with the following setup:
- **Database Name**: `milk_marketplace`
- **Collections**: users, shops, products, orders, subscriptions, reviews, otps

### Pre-populated Data

There's already a test shop with products in the database:

**Shop**: Dairy Fresh Shop
- Location: Bangalore (MG Road)
- Products: Fresh Cow Milk (₹60/litre), Fresh Paneer (₹350/kg)
- Status: Approved

## 🔄 Complete User Journey Testing

### Scenario 1: Customer Journey
1. Open app → Select "Customer"
2. Enter phone: `9876543210`
3. Enter OTP: `123456`
4. Enter name: `Test Customer`
5. See shops list with "Dairy Fresh Shop"
6. Click on shop to view products
7. Add products to cart
8. Go to cart and view items
9. Go to profile and logout

### Scenario 2: Vendor Journey
1. Open app → Select "Vendor"
2. Enter phone: `8899112233`
3. Enter OTP: `123456`
4. Enter shop name: `My Dairy Store`
5. Fill shop setup form:
   - Address: Full address
   - Phone: Contact number
   - Description: Brief description
   - Opening hours: e.g., "6:00 AM - 9:00 PM"
6. Submit and see "Waiting for admin approval"
7. Dashboard shows "Pending Approval"

### Scenario 3: Admin Journey
1. Open app → Select "Admin"
2. Enter phone: `1111111111`
3. Enter OTP: `123456`
4. Enter name: `Platform Admin`
5. View dashboard with analytics
6. Go to "Manage Vendors"
7. See pending vendor applications
8. Can approve/reject shops

## 🛠️ API Testing with curl

### Health Check
```bash
curl https://fresh-milk-hub-14.preview.emergentagent.com/api/health
```

### Get All Shops
```bash
curl https://fresh-milk-hub-14.preview.emergentagent.com/api/shops
```

### Complete Flow
```bash
# 1. Send OTP
curl -X POST https://fresh-milk-hub-14.preview.emergentagent.com/api/auth/send-otp \
  -H "Content-Type: application/json" \
  -d '{"phone":"9999999999"}'

# 2. Verify OTP
curl -X POST https://fresh-milk-hub-14.preview.emergentagent.com/api/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"phone":"9999999999","otp":"123456","role":"customer","name":"API Tester"}'

# Copy the access_token from response

# 3. Get current user
curl https://fresh-milk-hub-14.preview.emergentagent.com/api/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 📊 Current Database State

The database contains:
- ✅ 1 Approved Shop (Dairy Fresh Shop)
- ✅ 2 Products (Cow Milk, Paneer)
- ✅ Test users (customer, vendor, admin)

## 🚀 Features Implemented

### ✅ Fully Working
- Phone OTP authentication (all 3 roles)
- JWT token generation
- Customer shop browsing
- Shop detail viewing
- Product listing
- Vendor shop creation
- Admin shop approval
- Role-based access control
- Analytics dashboard

### 🚧 Partially Implemented
- Cart functionality (UI ready, checkout pending)
- Order placement (structure ready)
- Subscriptions (models ready)
- Reviews (UI pending)

### 📋 To Be Added
- Payment gateway integration
- Real SMS OTP
- Image upload to cloud
- Push notifications
- Order tracking
- Subscription automation

## 🔐 Security Notes

- JWT tokens expire after 7 days
- All protected endpoints require authentication
- Role-based authorization enforced
- MongoDB indexes created for performance

## 📱 Mobile App Features

The app works on:
- iOS devices (via Expo Go)
- Android devices (via Expo Go)
- Web browsers (limited features)

### Device Requirements
- iOS 13.0+ or Android 5.0+
- Internet connection
- Expo Go app installed

## 🐛 Known Issues

1. **Ngrok Tunnel Warnings**: Expo tunnel may take time to connect (can be ignored)
2. **Shadow Props Deprecation**: React Native warnings (cosmetic, doesn't affect functionality)
3. **Package Version Warnings**: Some packages use newer versions (working fine)

## 💡 Tips for Testing

1. **Use Different Phone Numbers** for different roles
2. **Clear app data** if you want to reset authentication
3. **Refresh** the app if you don't see updated data
4. **Check backend logs** for API call details

## 🎯 Next Steps for Production

1. **Replace Mock OTP** with Twilio/similar service
2. **Add Payment Gateway** (Razorpay recommended)
3. **Setup Image CDN** (AWS S3 or Cloudinary)
4. **Add Push Notifications** (Firebase)
5. **Implement Order Tracking** (real-time updates)
6. **Add Geolocation** for nearby shops
7. **Setup Analytics** (Google Analytics/Mixpanel)
8. **Add Error Tracking** (Sentry)

## 📞 Support

If you encounter any issues:
1. Check the README.md for detailed documentation
2. Review API logs in backend
3. Check MongoDB for data consistency
4. Test with curl to isolate frontend/backend issues

---

**Happy Testing! 🎉**
