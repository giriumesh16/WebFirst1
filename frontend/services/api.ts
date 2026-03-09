import axios from 'axios';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL || '';

class API {
  private client;
  
  constructor() {
    this.client = axios.create({
      baseURL: `${BACKEND_URL}/api`,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  setAuthToken(token: string | null) {
    if (token) {
      this.client.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      delete this.client.defaults.headers.common['Authorization'];
    }
  }

  // Auth
  async sendOTP(phone: string) {
    const response = await this.client.post('/auth/send-otp', { phone });
    return response.data;
  }

  async verifyOTP(phone: string, otp: string, role: string, name?: string) {
    const response = await this.client.post('/auth/verify-otp', { phone, otp, role, name });
    return response.data;
  }

  async getMe() {
    const response = await this.client.get('/auth/me');
    return response.data;
  }

  // Shops
  async getShops(lat?: number, lng?: number, radius?: number) {
    const params = lat && lng ? { lat, lng, radius } : {};
    const response = await this.client.get('/shops', { params });
    return response.data;
  }

  async getShop(shopId: string) {
    const response = await this.client.get(`/shops/${shopId}`);
    return response.data;
  }

  async createShop(shopData: any) {
    const response = await this.client.post('/shops', shopData);
    return response.data;
  }

  async getVendorShops() {
    const response = await this.client.get('/vendor/shops');
    return response.data;
  }

  // Products
  async getProducts(shopId?: string, category?: string) {
    const params = { shop_id: shopId, category };
    const response = await this.client.get('/products', { params });
    return response.data;
  }

  async createProduct(productData: any) {
    const response = await this.client.post('/products', productData);
    return response.data;
  }

  async updateProduct(productId: string, productData: any) {
    const response = await this.client.put(`/products/${productId}`, productData);
    return response.data;
  }

  async deleteProduct(productId: string) {
    const response = await this.client.delete(`/products/${productId}`);
    return response.data;
  }

  // Orders
  async createOrder(orderData: any) {
    const response = await this.client.post('/orders', orderData);
    return response.data;
  }

  async getOrders() {
    const response = await this.client.get('/orders');
    return response.data;
  }

  async updateOrderStatus(orderId: string, status: string) {
    const response = await this.client.patch(`/orders/${orderId}/status`, null, {
      params: { status }
    });
    return response.data;
  }

  // Reviews
  async createReview(reviewData: any) {
    const response = await this.client.post('/reviews', reviewData);
    return response.data;
  }

  async getShopReviews(shopId: string) {
    const response = await this.client.get(`/shops/${shopId}/reviews`);
    return response.data;
  }

  // Subscriptions
  async createSubscription(subscriptionData: any) {
    const response = await this.client.post('/subscriptions', subscriptionData);
    return response.data;
  }

  async getSubscriptions() {
    const response = await this.client.get('/subscriptions');
    return response.data;
  }

  // Admin
  async getVendors() {
    const response = await this.client.get('/admin/vendors');
    return response.data;
  }

  async approveShop(shopId: string, approved: boolean) {
    const response = await this.client.patch(`/admin/shops/${shopId}/approve`, null, {
      params: { approved }
    });
    return response.data;
  }

  async getAnalytics() {
    const response = await this.client.get('/admin/analytics');
    return response.data;
  }
}

export const api = new API();
