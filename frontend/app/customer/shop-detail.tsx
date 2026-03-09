import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, Image, TouchableOpacity, ActivityIndicator, FlatList } from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { api } from '../../services/api';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';

interface Product {
  _id: string;
  name: string;
  description: string;
  price: number;
  unit: string;
  category: string;
  image: string;
}

interface Shop {
  _id: string;
  name: string;
  address: string;
  rating: number;
  total_reviews: number;
  photos: string[];
  opening_hours: string;
  phone: string;
  description: string;
}

export default function ShopDetail() {
  const { id } = useLocalSearchParams();
  const [shop, setShop] = useState<Shop | null>(null);
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [cart, setCart] = useState<{[key: string]: number}>({});
  const router = useRouter();
  const { user } = useAuth();

  useEffect(() => {
    if (id) {
      loadShopDetails();
    }
  }, [id]);

  const loadShopDetails = async () => {
    try {
      const shopData = await api.getShop(id as string);
      const productsData = await api.getProducts(id as string);
      setShop(shopData);
      setProducts(productsData);
    } catch (error) {
      console.error('Error loading shop:', error);
    } finally {
      setLoading(false);
    }
  };

  const addToCart = (productId: string) => {
    setCart(prev => ({
      ...prev,
      [productId]: (prev[productId] || 0) + 1
    }));
  };

  const removeFromCart = (productId: string) => {
    setCart(prev => {
      const newCart = { ...prev };
      if (newCart[productId] > 1) {
        newCart[productId]--;
      } else {
        delete newCart[productId];
      }
      return newCart;
    });
  };

  const getTotalItems = () => {
    return Object.values(cart).reduce((sum, qty) => sum + qty, 0);
  };

  const renderProduct = ({ item }: { item: Product }) => (
    <View style={styles.productCard}>
      <View style={styles.productImageContainer}>
        {item.image ? (
          <Image source={{ uri: item.image }} style={styles.productImage} />
        ) : (
          <View style={[styles.productImage, styles.productImagePlaceholder]}>
            <Ionicons name="cube" size={32} color="#95A5A6" />
          </View>
        )}
      </View>
      
      <View style={styles.productInfo}>
        <Text style={styles.productName}>{item.name}</Text>
        {item.description && (
          <Text style={styles.productDesc} numberOfLines={1}>{item.description}</Text>
        )}
        <View style={styles.productFooter}>
          <View>
            <Text style={styles.productPrice}>₹{item.price}</Text>
            <Text style={styles.productUnit}>per {item.unit}</Text>
          </View>
          
          {cart[item._id] ? (
            <View style={styles.quantityControl}>
              <TouchableOpacity 
                style={styles.quantityButton}
                onPress={() => removeFromCart(item._id)}
              >
                <Ionicons name="remove" size={20} color="#fff" />
              </TouchableOpacity>
              <Text style={styles.quantityText}>{cart[item._id]}</Text>
              <TouchableOpacity 
                style={styles.quantityButton}
                onPress={() => addToCart(item._id)}
              >
                <Ionicons name="add" size={20} color="#fff" />
              </TouchableOpacity>
            </View>
          ) : (
            <TouchableOpacity 
              style={styles.addButton}
              onPress={() => addToCart(item._id)}
            >
              <Text style={styles.addButtonText}>Add</Text>
            </TouchableOpacity>
          )}
        </View>
      </View>
    </View>
  );

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#4A90E2" />
      </View>
    );
  }

  if (!shop) {
    return (
      <View style={styles.centerContainer}>
        <Text>Shop not found</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#fff" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>{shop.name}</Text>
        <TouchableOpacity onPress={() => {}}>
          <Ionicons name="share-outline" size={24} color="#fff" />
        </TouchableOpacity>
      </View>

      <ScrollView style={styles.content}>
        {/* Shop Image */}
        {shop.photos && shop.photos[0] ? (
          <Image source={{ uri: shop.photos[0] }} style={styles.shopImage} />
        ) : (
          <View style={[styles.shopImage, styles.shopImagePlaceholder]}>
            <Ionicons name="storefront" size={80} color="#95A5A6" />
          </View>
        )}

        {/* Shop Info */}
        <View style={styles.shopInfo}>
          <Text style={styles.shopName}>{shop.name}</Text>
          
          <View style={styles.ratingRow}>
            <Ionicons name="star" size={20} color="#F39C12" />
            <Text style={styles.ratingText}>
              {shop.rating > 0 ? shop.rating.toFixed(1) : 'New'}
            </Text>
            {shop.total_reviews > 0 && (
              <Text style={styles.reviewCount}>({shop.total_reviews} reviews)</Text>
            )}
          </View>

          <View style={styles.infoRow}>
            <Ionicons name="location" size={18} color="#E74C3C" />
            <Text style={styles.infoText}>{shop.address}</Text>
          </View>

          <View style={styles.infoRow}>
            <Ionicons name="time" size={18} color="#27AE60" />
            <Text style={styles.infoText}>{shop.opening_hours}</Text>
          </View>

          <View style={styles.infoRow}>
            <Ionicons name="call" size={18} color="#4A90E2" />
            <Text style={styles.infoText}>{shop.phone}</Text>
          </View>

          {shop.description && (
            <Text style={styles.shopDescription}>{shop.description}</Text>
          )}
        </View>

        {/* Products */}
        <View style={styles.productsSection}>
          <Text style={styles.sectionTitle}>Products</Text>
          
          {products.length > 0 ? (
            <FlatList
              data={products}
              renderItem={renderProduct}
              keyExtractor={(item) => item._id}
              numColumns={2}
              scrollEnabled={false}
              columnWrapperStyle={styles.productRow}
            />
          ) : (
            <View style={styles.emptyProducts}>
              <Ionicons name="cube-outline" size={48} color="#BDC3C7" />
              <Text style={styles.emptyText}>No products available</Text>
            </View>
          )}
        </View>
      </ScrollView>

      {/* Cart Button */}
      {getTotalItems() > 0 && (
        <TouchableOpacity 
          style={styles.cartButton}
          onPress={() => router.push(`/customer/cart?shopId=${id}`)}
        >
          <View style={styles.cartButtonContent}>
            <View style={styles.cartBadge}>
              <Text style={styles.cartBadgeText}>{getTotalItems()}</Text>
            </View>
            <Text style={styles.cartButtonText}>View Cart</Text>
            <Ionicons name="arrow-forward" size={20} color="#fff" />
          </View>
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F7FA',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: 48,
    paddingBottom: 16,
    paddingHorizontal: 16,
    backgroundColor: '#4A90E2',
  },
  backButton: {
    padding: 8,
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#fff',
    flex: 1,
    textAlign: 'center',
  },
  content: {
    flex: 1,
  },
  shopImage: {
    width: '100%',
    height: 240,
  },
  shopImagePlaceholder: {
    backgroundColor: '#ECF0F1',
    justifyContent: 'center',
    alignItems: 'center',
  },
  shopInfo: {
    backgroundColor: '#fff',
    padding: 20,
    marginBottom: 8,
  },
  shopName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#2C3E50',
    marginBottom: 12,
  },
  ratingRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  ratingText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#2C3E50',
    marginLeft: 6,
  },
  reviewCount: {
    fontSize: 14,
    color: '#95A5A6',
    marginLeft: 6,
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  infoText: {
    fontSize: 14,
    color: '#7F8C8D',
    marginLeft: 8,
    flex: 1,
  },
  shopDescription: {
    fontSize: 14,
    color: '#7F8C8D',
    marginTop: 8,
    lineHeight: 20,
  },
  productsSection: {
    backgroundColor: '#fff',
    padding: 20,
    marginBottom: 80,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#2C3E50',
    marginBottom: 16,
  },
  productRow: {
    justifyContent: 'space-between',
  },
  productCard: {
    width: '48%',
    backgroundColor: '#F8F9FA',
    borderRadius: 12,
    marginBottom: 16,
    overflow: 'hidden',
  },
  productImageContainer: {
    width: '100%',
    height: 120,
  },
  productImage: {
    width: '100%',
    height: '100%',
  },
  productImagePlaceholder: {
    backgroundColor: '#E8EAED',
    justifyContent: 'center',
    alignItems: 'center',
  },
  productInfo: {
    padding: 12,
  },
  productName: {
    fontSize: 14,
    fontWeight: '600',
    color: '#2C3E50',
    marginBottom: 4,
  },
  productDesc: {
    fontSize: 12,
    color: '#95A5A6',
    marginBottom: 8,
  },
  productFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  productPrice: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#27AE60',
  },
  productUnit: {
    fontSize: 10,
    color: '#95A5A6',
  },
  addButton: {
    backgroundColor: '#4A90E2',
    paddingHorizontal: 16,
    paddingVertical: 6,
    borderRadius: 6,
  },
  addButtonText: {
    color: '#fff',
    fontSize: 12,
    fontWeight: '600',
  },
  quantityControl: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  quantityButton: {
    backgroundColor: '#4A90E2',
    width: 24,
    height: 24,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
  },
  quantityText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#2C3E50',
    marginHorizontal: 12,
  },
  emptyProducts: {
    alignItems: 'center',
    paddingVertical: 40,
  },
  emptyText: {
    fontSize: 16,
    color: '#95A5A6',
    marginTop: 12,
  },
  cartButton: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: '#27AE60',
    padding: 16,
    margin: 16,
    borderRadius: 12,
  },
  cartButtonContent: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
  },
  cartBadge: {
    backgroundColor: '#fff',
    width: 24,
    height: 24,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  cartBadgeText: {
    fontSize: 12,
    fontWeight: 'bold',
    color: '#27AE60',
  },
  cartButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
    flex: 1,
  },
});
