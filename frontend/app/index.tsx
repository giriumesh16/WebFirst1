import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Image } from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';

export default function Index() {
  const router = useRouter();

  return (
    <View style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Ionicons name="water" size={48} color="#4A90E2" />
        <Text style={styles.title}>Milk Marketplace</Text>
        <Text style={styles.subtitle}>Fresh Dairy at Your Doorstep</Text>
      </View>

      {/* Role Selection */}
      <View style={styles.roleContainer}>
        <Text style={styles.roleTitle}>Select Your Role</Text>
        
        <TouchableOpacity 
          style={[styles.roleCard, styles.customerCard]}
          onPress={() => router.push('/customer/auth')}
        >
          <Ionicons name="cart" size={40} color="#fff" />
          <Text style={styles.roleCardTitle}>Customer</Text>
          <Text style={styles.roleCardDesc}>Order fresh dairy products</Text>
        </TouchableOpacity>

        <TouchableOpacity 
          style={[styles.roleCard, styles.vendorCard]}
          onPress={() => router.push('/vendor/auth')}
        >
          <Ionicons name="storefront" size={40} color="#fff" />
          <Text style={styles.roleCardTitle}>Vendor</Text>
          <Text style={styles.roleCardDesc}>Manage your dairy shop</Text>
        </TouchableOpacity>

        <TouchableOpacity 
          style={[styles.roleCard, styles.adminCard]}
          onPress={() => router.push('/admin/auth')}
        >
          <Ionicons name="shield" size={40} color="#fff" />
          <Text style={styles.roleCardTitle}>Admin</Text>
          <Text style={styles.roleCardDesc}>Manage the platform</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F7FA',
  },
  header: {
    alignItems: 'center',
    paddingTop: 80,
    paddingBottom: 40,
    backgroundColor: '#fff',
    borderBottomLeftRadius: 24,
    borderBottomRightRadius: 24,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 5,
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#2C3E50',
    marginTop: 16,
  },
  subtitle: {
    fontSize: 16,
    color: '#7F8C8D',
    marginTop: 8,
  },
  roleContainer: {
    flex: 1,
    padding: 24,
    paddingTop: 40,
  },
  roleTitle: {
    fontSize: 24,
    fontWeight: '600',
    color: '#2C3E50',
    marginBottom: 24,
    textAlign: 'center',
  },
  roleCard: {
    borderRadius: 16,
    padding: 24,
    marginBottom: 16,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.15,
    shadowRadius: 8,
    elevation: 6,
  },
  customerCard: {
    backgroundColor: '#4A90E2',
  },
  vendorCard: {
    backgroundColor: '#27AE60',
  },
  adminCard: {
    backgroundColor: '#E74C3C',
  },
  roleCardTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginTop: 16,
  },
  roleCardDesc: {
    fontSize: 14,
    color: '#fff',
    opacity: 0.9,
    marginTop: 8,
  },
});
