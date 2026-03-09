#!/usr/bin/env python3
"""
Comprehensive Backend API Tests for Milk Marketplace
Tests all authentication flows, CRUD operations, and role-based access control
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional

# Configuration
BASE_URL = "https://fresh-milk-hub-14.preview.emergentagent.com/api"
HARDCODED_OTP = "123456"

class MilkMarketplaceAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.tokens = {}  # Store tokens for different users
        self.users = {}   # Store user data
        self.shops = {}   # Store created shops
        self.products = {} # Store created products
        self.orders = {}  # Store created orders
        
    def log(self, message: str, level: str = "INFO"):
        """Log test messages with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
        
    def make_request(self, method: str, endpoint: str, data: Dict = None, 
                    headers: Dict = None, token: str = None) -> Dict[str, Any]:
        """Make HTTP request with proper error handling"""
        url = f"{self.base_url}{endpoint}"
        
        # Add authorization header if token provided
        if token:
            if not headers:
                headers = {}
            headers["Authorization"] = f"Bearer {token}"
            
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, params=data)
            elif method.upper() == "POST":
                response = requests.post(url, json=data, headers=headers)
            elif method.upper() == "PUT":
                response = requests.put(url, json=data, headers=headers)
            elif method.upper() == "PATCH":
                response = requests.patch(url, json=data, headers=headers)
            elif method.upper() == "DELETE":
                response = requests.delete(url, headers=headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
                
            return {
                "status_code": response.status_code,
                "data": response.json() if response.content else {},
                "success": 200 <= response.status_code < 300
            }
        except requests.exceptions.RequestException as e:
            self.log(f"Request failed: {str(e)}", "ERROR")
            return {"status_code": 0, "data": {"error": str(e)}, "success": False}
        except json.JSONDecodeError:
            return {
                "status_code": response.status_code,
                "data": {"error": "Invalid JSON response"},
                "success": False
            }
    
    def test_health_check(self) -> bool:
        """Test basic API health"""
        self.log("Testing API health check...")
        
        # Test root endpoint
        result = self.make_request("GET", "/")
        if not result["success"]:
            self.log(f"Root endpoint failed: {result}", "ERROR")
            return False
            
        # Test health endpoint
        result = self.make_request("GET", "/health")
        if not result["success"]:
            self.log(f"Health endpoint failed: {result}", "ERROR")
            return False
            
        self.log("✅ API health check passed")
        return True
    
    def test_send_otp(self, phone: str) -> bool:
        """Test OTP sending"""
        self.log(f"Testing OTP send for phone: {phone}")
        
        data = {"phone": phone}
        result = self.make_request("POST", "/auth/send-otp", data)
        
        if not result["success"]:
            self.log(f"❌ Send OTP failed: {result}", "ERROR")
            return False
            
        if "otp" not in result["data"]:
            self.log(f"❌ OTP not returned in response: {result['data']}", "ERROR")
            return False
            
        if result["data"]["otp"] != HARDCODED_OTP:
            self.log(f"❌ Wrong OTP returned. Expected: {HARDCODED_OTP}, Got: {result['data']['otp']}", "ERROR")
            return False
            
        self.log(f"✅ OTP sent successfully for {phone}")
        return True
    
    def test_verify_otp(self, phone: str, role: str, name: str = None) -> Optional[str]:
        """Test OTP verification and return token"""
        self.log(f"Testing OTP verification for phone: {phone}, role: {role}")
        
        data = {
            "phone": phone,
            "otp": HARDCODED_OTP,
            "role": role
        }
        if name:
            data["name"] = name
            
        result = self.make_request("POST", "/auth/verify-otp", data)
        
        if not result["success"]:
            self.log(f"❌ OTP verification failed: {result}", "ERROR")
            return None
            
        response_data = result["data"]
        if "access_token" not in response_data:
            self.log(f"❌ No access token in response: {response_data}", "ERROR")
            return None
            
        if "user" not in response_data:
            self.log(f"❌ No user data in response: {response_data}", "ERROR")
            return None
            
        token = response_data["access_token"]
        user = response_data["user"]
        
        # Store token and user data
        self.tokens[role] = token
        self.users[role] = user
        
        self.log(f"✅ OTP verification successful for {phone} as {role}")
        self.log(f"   User ID: {user.get('_id')}, Name: {user.get('name')}")
        return token
    
    def test_get_me(self, role: str) -> bool:
        """Test getting current user info"""
        self.log(f"Testing /auth/me for {role}")
        
        if role not in self.tokens:
            self.log(f"❌ No token available for role: {role}", "ERROR")
            return False
            
        result = self.make_request("GET", "/auth/me", token=self.tokens[role])
        
        if not result["success"]:
            self.log(f"❌ Get me failed for {role}: {result}", "ERROR")
            return False
            
        user_data = result["data"]
        if user_data.get("role") != role:
            self.log(f"❌ Wrong role returned. Expected: {role}, Got: {user_data.get('role')}", "ERROR")
            return False
            
        self.log(f"✅ Get me successful for {role}")
        return True
    
    def test_auth_flow_complete(self) -> bool:
        """Test complete authentication flow for all roles"""
        self.log("=== Testing Complete Authentication Flow ===")
        
        test_users = [
            {"phone": "+919876543210", "role": "customer", "name": "John Customer"},
            {"phone": "+919876543211", "role": "vendor", "name": "Jane Vendor"},
            {"phone": "+919876543212", "role": "admin", "name": "Admin User"}
        ]
        
        success = True
        
        for user in test_users:
            # Test OTP send
            if not self.test_send_otp(user["phone"]):
                success = False
                continue
                
            # Small delay to ensure OTP is stored
            time.sleep(0.5)
            
            # Test OTP verify
            token = self.test_verify_otp(user["phone"], user["role"], user["name"])
            if not token:
                success = False
                continue
                
            # Test get me
            if not self.test_get_me(user["role"]):
                success = False
                
        return success
    
    def test_shop_creation(self) -> bool:
        """Test shop creation by vendor"""
        self.log("=== Testing Shop Creation ===")
        
        if "vendor" not in self.tokens:
            self.log("❌ No vendor token available", "ERROR")
            return False
            
        shop_data = {
            "name": "Fresh Milk Dairy",
            "description": "Premium quality milk and dairy products",
            "address": "123 Dairy Lane, Milk City, MC 12345",
            "location": {
                "type": "Point",
                "coordinates": [77.2090, 28.6139]  # Delhi coordinates
            },
            "vendor_id": self.users["vendor"]["_id"],
            "phone": "+919876543211",
            "opening_hours": "5:00 AM - 10:00 PM",
            "delivery_radius": 8.0,
            "photos": [],
            "is_active": True,
            "is_approved": False
        }
        
        result = self.make_request("POST", "/shops", shop_data, token=self.tokens["vendor"])
        
        if not result["success"]:
            self.log(f"❌ Shop creation failed: {result}", "ERROR")
            return False
            
        shop = result["data"]
        # Handle both 'id' and '_id' fields
        shop_id = shop.get("id") or shop.get("_id")
        if not shop_id:
            self.log(f"❌ No shop ID in response: {shop}", "ERROR")
            return False
            
        # Normalize the ID field
        shop["id"] = shop_id
        self.shops["vendor_shop"] = shop
        self.log(f"✅ Shop created successfully: {shop['name']} (ID: {shop_id})")
        return True
    
    def test_shop_creation_unauthorized(self) -> bool:
        """Test shop creation by non-vendor (should fail)"""
        self.log("Testing unauthorized shop creation...")
        
        if "customer" not in self.tokens:
            self.log("❌ No customer token available", "ERROR")
            return False
            
        shop_data = {
            "name": "Unauthorized Shop",
            "address": "Should not work",
            "location": {"type": "Point", "coordinates": [77.2090, 28.6139]},
            "vendor_id": "fake_id",
            "phone": "+919999999999"
        }
        
        result = self.make_request("POST", "/shops", shop_data, token=self.tokens["customer"])
        
        if result["success"]:
            self.log(f"❌ Shop creation should have failed for customer: {result}", "ERROR")
            return False
            
        if result["status_code"] != 403:
            self.log(f"❌ Expected 403, got {result['status_code']}", "ERROR")
            return False
            
        self.log("✅ Shop creation properly blocked for non-vendor")
        return True
    
    def test_shop_listing(self) -> bool:
        """Test public shop listing"""
        self.log("=== Testing Shop Listing ===")
        
        # First approve the shop as admin
        if "admin" in self.tokens and "vendor_shop" in self.shops:
            shop_id = self.shops["vendor_shop"]["id"]
            approve_result = self.make_request(
                "PATCH", 
                f"/admin/shops/{shop_id}/approve",
                {"approved": True},
                token=self.tokens["admin"]
            )
            if approve_result["success"]:
                self.log("✅ Shop approved by admin")
            else:
                self.log(f"⚠️ Shop approval failed: {approve_result}", "WARN")
        
        # Test public listing (no auth required)
        result = self.make_request("GET", "/shops")
        
        if not result["success"]:
            self.log(f"❌ Shop listing failed: {result}", "ERROR")
            return False
            
        shops = result["data"]
        if not isinstance(shops, list):
            self.log(f"❌ Expected list of shops, got: {type(shops)}", "ERROR")
            return False
            
        self.log(f"✅ Shop listing successful, found {len(shops)} shops")
        
        # Test with location parameters
        result = self.make_request("GET", "/shops", {"lat": 28.6139, "lng": 77.2090, "radius": 10})
        
        if not result["success"]:
            self.log(f"❌ Shop listing with location failed: {result}", "ERROR")
            return False
            
        self.log("✅ Shop listing with location parameters successful")
        return True
    
    def test_product_creation(self) -> bool:
        """Test product creation by vendor"""
        self.log("=== Testing Product Creation ===")
        
        if "vendor" not in self.tokens:
            self.log("❌ No vendor token available", "ERROR")
            return False
            
        if "vendor_shop" not in self.shops:
            self.log("❌ No shop available for product creation", "ERROR")
            return False
            
        product_data = {
            "name": "Fresh Whole Milk",
            "description": "Pure, fresh whole milk from grass-fed cows",
            "category": "milk",
            "price": 60.0,
            "unit": "litre",
            "image": None,
            "shop_id": self.shops["vendor_shop"]["id"],
            "in_stock": True
        }
        
        result = self.make_request("POST", "/products", product_data, token=self.tokens["vendor"])
        
        if not result["success"]:
            self.log(f"❌ Product creation failed: {result}", "ERROR")
            return False
            
        product = result["data"]
        # Handle both 'id' and '_id' fields
        product_id = product.get("id") or product.get("_id")
        if not product_id:
            self.log(f"❌ No product ID in response: {product}", "ERROR")
            return False
            
        # Normalize the ID field
        product["id"] = product_id
        self.products["milk"] = product
        self.log(f"✅ Product created successfully: {product['name']} (ID: {product_id})")
        
        # Create another product
        product_data2 = {
            "name": "Fresh Paneer",
            "description": "Homemade cottage cheese",
            "category": "paneer",
            "price": 120.0,
            "unit": "kg",
            "shop_id": self.shops["vendor_shop"]["id"],
            "in_stock": True
        }
        
        result2 = self.make_request("POST", "/products", product_data2, token=self.tokens["vendor"])
        if result2["success"]:
            product2 = result2["data"]
            product2_id = product2.get("id") or product2.get("_id")
            product2["id"] = product2_id
            self.products["paneer"] = product2
            self.log(f"✅ Second product created: {product2['name']}")
        
        return True
    
    def test_product_listing(self) -> bool:
        """Test product listing"""
        self.log("Testing product listing...")
        
        # Test all products
        result = self.make_request("GET", "/products")
        
        if not result["success"]:
            self.log(f"❌ Product listing failed: {result}", "ERROR")
            return False
            
        products = result["data"]
        if not isinstance(products, list):
            self.log(f"❌ Expected list of products, got: {type(products)}", "ERROR")
            return False
            
        self.log(f"✅ Product listing successful, found {len(products)} products")
        
        # Test filtering by shop
        if "vendor_shop" in self.shops:
            shop_id = self.shops["vendor_shop"]["id"]
            result = self.make_request("GET", "/products", {"shop_id": shop_id})
            
            if result["success"]:
                shop_products = result["data"]
                self.log(f"✅ Shop-specific product listing successful, found {len(shop_products)} products")
            else:
                self.log(f"⚠️ Shop-specific product listing failed: {result}", "WARN")
        
        # Test filtering by category
        result = self.make_request("GET", "/products", {"category": "milk"})
        if result["success"]:
            milk_products = result["data"]
            self.log(f"✅ Category filtering successful, found {len(milk_products)} milk products")
        
        return True
    
    def test_order_creation(self) -> bool:
        """Test order creation by customer"""
        self.log("=== Testing Order Creation ===")
        
        if "customer" not in self.tokens:
            self.log("❌ No customer token available", "ERROR")
            return False
            
        if not self.products:
            self.log("❌ No products available for order creation", "ERROR")
            return False
            
        # Create order with available products
        order_items = []
        total = 0
        
        for product_key, product in self.products.items():
            quantity = 2.0
            item_total = quantity * product["price"]
            total += item_total
            
            order_items.append({
                "product_id": product["id"],
                "product_name": product["name"],
                "quantity": quantity,
                "price": product["price"],
                "total": item_total
            })
        
        order_data = {
            "customer_id": self.users["customer"]["_id"],
            "shop_id": self.shops["vendor_shop"]["id"],
            "items": order_items,
            "subtotal": total,
            "delivery_fee": 20.0,
            "total": total + 20.0,
            "delivery_address": "456 Customer Street, Customer City, CC 67890",
            "payment_method": "cod",
            "payment_status": "pending",
            "order_status": "placed"
        }
        
        result = self.make_request("POST", "/orders", order_data, token=self.tokens["customer"])
        
        if not result["success"]:
            self.log(f"❌ Order creation failed: {result}", "ERROR")
            return False
            
        order = result["data"]
        # Handle both 'id' and '_id' fields
        order_id = order.get("id") or order.get("_id")
        if not order_id:
            self.log(f"❌ No order ID in response: {order}", "ERROR")
            return False
            
        # Normalize the ID field
        order["id"] = order_id
        self.orders["customer_order"] = order
        self.log(f"✅ Order created successfully: {order['order_number']} (ID: {order_id})")
        return True
    
    def test_order_listing(self) -> bool:
        """Test order listing for different roles"""
        self.log("Testing order listing...")
        
        success = True
        
        # Test customer orders
        if "customer" in self.tokens:
            result = self.make_request("GET", "/orders", token=self.tokens["customer"])
            if result["success"]:
                customer_orders = result["data"]
                self.log(f"✅ Customer order listing successful, found {len(customer_orders)} orders")
            else:
                self.log(f"❌ Customer order listing failed: {result}", "ERROR")
                success = False
        
        # Test vendor orders
        if "vendor" in self.tokens:
            result = self.make_request("GET", "/orders", token=self.tokens["vendor"])
            if result["success"]:
                vendor_orders = result["data"]
                self.log(f"✅ Vendor order listing successful, found {len(vendor_orders)} orders")
            else:
                self.log(f"❌ Vendor order listing failed: {result}", "ERROR")
                success = False
        
        # Test admin orders
        if "admin" in self.tokens:
            result = self.make_request("GET", "/orders", token=self.tokens["admin"])
            if result["success"]:
                admin_orders = result["data"]
                self.log(f"✅ Admin order listing successful, found {len(admin_orders)} orders")
            else:
                self.log(f"❌ Admin order listing failed: {result}", "ERROR")
                success = False
        
        return success
    
    def test_admin_analytics(self) -> bool:
        """Test admin analytics endpoint"""
        self.log("=== Testing Admin Analytics ===")
        
        if "admin" not in self.tokens:
            self.log("❌ No admin token available", "ERROR")
            return False
            
        result = self.make_request("GET", "/admin/analytics", token=self.tokens["admin"])
        
        if not result["success"]:
            self.log(f"❌ Admin analytics failed: {result}", "ERROR")
            return False
            
        analytics = result["data"]
        required_fields = ["total_users", "total_vendors", "total_shops", "total_orders", "total_revenue"]
        
        for field in required_fields:
            if field not in analytics:
                self.log(f"❌ Missing field in analytics: {field}", "ERROR")
                return False
                
        self.log("✅ Admin analytics successful")
        self.log(f"   Users: {analytics['total_users']}, Vendors: {analytics['total_vendors']}")
        self.log(f"   Shops: {analytics['total_shops']}, Orders: {analytics['total_orders']}")
        self.log(f"   Revenue: ₹{analytics['total_revenue']}")
        return True
    
    def test_admin_analytics_unauthorized(self) -> bool:
        """Test admin analytics with non-admin user (should fail)"""
        self.log("Testing unauthorized admin analytics access...")
        
        if "customer" not in self.tokens:
            self.log("❌ No customer token available", "ERROR")
            return False
            
        result = self.make_request("GET", "/admin/analytics", token=self.tokens["customer"])
        
        if result["success"]:
            self.log(f"❌ Admin analytics should have failed for customer: {result}", "ERROR")
            return False
            
        if result["status_code"] != 403:
            self.log(f"❌ Expected 403, got {result['status_code']}", "ERROR")
            return False
            
        self.log("✅ Admin analytics properly blocked for non-admin")
        return True
    
    def test_role_based_access_control(self) -> bool:
        """Test role-based access control"""
        self.log("=== Testing Role-Based Access Control ===")
        
        success = True
        
        # Test shop creation authorization
        if not self.test_shop_creation_unauthorized():
            success = False
            
        # Test admin analytics authorization
        if not self.test_admin_analytics_unauthorized():
            success = False
            
        return success
    
    def run_all_tests(self) -> Dict[str, bool]:
        """Run all tests and return results"""
        self.log("🚀 Starting Milk Marketplace API Tests")
        self.log(f"Base URL: {self.base_url}")
        
        results = {}
        
        # Test 1: Health Check
        results["health_check"] = self.test_health_check()
        
        # Test 2: Authentication Flow
        results["auth_flow"] = self.test_auth_flow_complete()
        
        # Test 3: Shop Management
        results["shop_creation"] = self.test_shop_creation()
        results["shop_listing"] = self.test_shop_listing()
        
        # Test 4: Product Management
        results["product_creation"] = self.test_product_creation()
        results["product_listing"] = self.test_product_listing()
        
        # Test 5: Order Management
        results["order_creation"] = self.test_order_creation()
        results["order_listing"] = self.test_order_listing()
        
        # Test 6: Admin Features
        results["admin_analytics"] = self.test_admin_analytics()
        
        # Test 7: Role-Based Access Control
        results["rbac"] = self.test_role_based_access_control()
        
        # Summary
        self.log("\n" + "="*60)
        self.log("TEST SUMMARY")
        self.log("="*60)
        
        passed = 0
        total = len(results)
        
        for test_name, passed_test in results.items():
            status = "✅ PASS" if passed_test else "❌ FAIL"
            self.log(f"{test_name.replace('_', ' ').title()}: {status}")
            if passed_test:
                passed += 1
        
        self.log(f"\nOverall: {passed}/{total} tests passed")
        
        if passed == total:
            self.log("🎉 All tests passed! Backend API is working correctly.")
        else:
            self.log(f"⚠️ {total - passed} test(s) failed. Please check the logs above.")
        
        return results

def main():
    """Main test execution"""
    tester = MilkMarketplaceAPITester()
    results = tester.run_all_tests()
    
    # Return exit code based on results
    all_passed = all(results.values())
    return 0 if all_passed else 1

if __name__ == "__main__":
    exit(main())