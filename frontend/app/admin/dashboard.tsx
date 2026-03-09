import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, RefreshControl, Alert } from 'react-native';
import { useRouter } from 'expo-router';
import { useAuth } from '../../contexts/AuthContext';
import { api } from '../../services/api';
import { Ionicons } from '@expo/vector-icons';

interface Analytics {
  total_users: number;
  total_vendors: number;
  total_shops: number;
  total_orders: number;
  total_revenue: number;
}

export default function AdminDashboard() {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const { user, logout } = useAuth();
  const router = useRouter();

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const data = await api.getAnalytics();
      setAnalytics(data);
    } catch (error) {
      console.error('Error loading analytics:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleRefresh = () => {
    setRefreshing(true);
    loadData();
  };

  const handleLogout = () => {
    Alert.alert(
      'Logout',
      'Are you sure you want to logout?',
      [
        { text: 'Cancel', style: 'cancel' },
        { 
          text: 'Logout', 
          style: 'destructive',
          onPress: async () => {
            await logout();
            router.replace('/');
          }
        }
      ]
    );
  };

  return (
    <ScrollView 
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={handleRefresh} />
      }
    >
      {/* Header */}
      <View style={styles.header}>
        <View>
          <Text style={styles.greeting}>Hello, {user?.name}!</Text>
          <Text style={styles.headerSubtitle}>Admin Dashboard</Text>
        </View>
        <TouchableOpacity onPress={handleLogout}>
          <Ionicons name="log-out-outline" size={28} color="#fff" />
        </TouchableOpacity>
      </View>

      {/* Analytics Cards */}
      {analytics && (
        <>
          <View style={styles.statsRow}>
            <View style={styles.statCard}>
              <Ionicons name="people" size={32} color="#4A90E2" />
              <Text style={styles.statValue}>{analytics.total_users}</Text>
              <Text style={styles.statLabel}>Total Users</Text>
            </View>

            <View style={styles.statCard}>
              <Ionicons name="storefront" size={32} color="#27AE60" />
              <Text style={styles.statValue}>{analytics.total_vendors}</Text>
              <Text style={styles.statLabel}>Vendors</Text>
            </View>
          </View>

          <View style={styles.statsRow}>
            <View style={styles.statCard}>
              <Ionicons name="business" size={32} color="#9B59B6" />
              <Text style={styles.statValue}>{analytics.total_shops}</Text>
              <Text style={styles.statLabel}>Total Shops</Text>
            </View>

            <View style={styles.statCard}>
              <Ionicons name="receipt" size={32} color="#F39C12" />
              <Text style={styles.statValue}>{analytics.total_orders}</Text>
              <Text style={styles.statLabel}>Total Orders</Text>
            </View>
          </View>

          <View style={styles.revenueCard}>
            <View style={styles.revenueHeader}>
              <Ionicons name="cash" size={40} color="#27AE60" />
              <Text style={styles.revenueLabel}>Total Revenue</Text>
            </View>
            <Text style={styles.revenueValue}>₹{analytics.total_revenue.toFixed(2)}</Text>
          </View>
        </>
      )}

      {/* Management Options */}
      <View style={styles.actionsContainer}>
        <Text style={styles.sectionTitle}>Platform Management</Text>
        
        <TouchableOpacity 
          style={styles.actionButton}
          onPress={() => router.push('/admin/vendors')}
        >
          <Ionicons name="people" size={24} color="#4A90E2" />
          <View style={styles.actionContent}>
            <Text style={styles.actionTitle}>Manage Vendors</Text>
            <Text style={styles.actionDesc}>Approve or reject vendor applications</Text>
          </View>
          <Ionicons name="chevron-forward" size={20} color="#BDC3C7" />
        </TouchableOpacity>

        <TouchableOpacity 
          style={styles.actionButton}
          onPress={() => router.push('/admin/orders')}
        >
          <Ionicons name="receipt" size={24} color="#27AE60" />
          <View style={styles.actionContent}>
            <Text style={styles.actionTitle}>View All Orders</Text>
            <Text style={styles.actionDesc}>Monitor platform orders</Text>
          </View>
          <Ionicons name="chevron-forward" size={20} color="#BDC3C7" />
        </TouchableOpacity>

        <TouchableOpacity style={styles.actionButton}>
          <Ionicons name="flag" size={24} color="#E74C3C" />
          <View style={styles.actionContent}>
            <Text style={styles.actionTitle}>Content Moderation</Text>
            <Text style={styles.actionDesc}>Review flagged content</Text>
          </View>
          <Ionicons name="chevron-forward" size={20} color="#BDC3C7" />
        </TouchableOpacity>

        <TouchableOpacity style={styles.actionButton}>
          <Ionicons name="star" size={24} color="#F39C12" />
          <View style={styles.actionContent}>
            <Text style={styles.actionTitle}>Reviews</Text>
            <Text style={styles.actionDesc}>Manage reviews and ratings</Text>
          </View>
          <Ionicons name="chevron-forward" size={20} color="#BDC3C7" />
        </TouchableOpacity>

        <TouchableOpacity style={styles.actionButton}>
          <Ionicons name="settings" size={24} color="#95A5A6" />
          <View style={styles.actionContent}>
            <Text style={styles.actionTitle}>Platform Settings</Text>
            <Text style={styles.actionDesc}>Configure platform parameters</Text>
          </View>
          <Ionicons name="chevron-forward" size={20} color="#BDC3C7" />
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F7FA',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 24,
    paddingTop: 56,
    backgroundColor: '#E74C3C',
  },
  greeting: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#FADBD8',
    marginTop: 4,
  },
  statsRow: {
    flexDirection: 'row',
    padding: 16,
    paddingBottom: 8,
  },
  statCard: {
    flex: 1,
    backgroundColor: '#fff',
    padding: 20,
    borderRadius: 12,
    alignItems: 'center',
    marginHorizontal: 4,
  },
  statValue: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#2C3E50',
    marginTop: 12,
  },
  statLabel: {
    fontSize: 12,
    color: '#7F8C8D',
    marginTop: 4,
    textAlign: 'center',
  },
  revenueCard: {
    backgroundColor: '#fff',
    margin: 16,
    marginTop: 8,
    padding: 24,
    borderRadius: 12,
    alignItems: 'center',
  },
  revenueHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  revenueLabel: {
    fontSize: 16,
    color: '#7F8C8D',
    marginLeft: 12,
  },
  revenueValue: {
    fontSize: 36,
    fontWeight: 'bold',
    color: '#27AE60',
  },
  actionsContainer: {
    backgroundColor: '#fff',
    margin: 16,
    marginTop: 0,
    padding: 20,
    borderRadius: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#2C3E50',
    marginBottom: 16,
  },
  actionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    borderRadius: 12,
    backgroundColor: '#F8F9FA',
    marginBottom: 12,
  },
  actionContent: {
    flex: 1,
    marginLeft: 16,
  },
  actionTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#2C3E50',
  },
  actionDesc: {
    fontSize: 12,
    color: '#95A5A6',
    marginTop: 2,
  },
});
