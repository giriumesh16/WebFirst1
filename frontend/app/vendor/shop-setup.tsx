import React, { useState } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, Alert, ScrollView, ActivityIndicator, KeyboardAvoidingView, Platform } from 'react-native';
import { useRouter } from 'expo-router';
import { api } from '../../services/api';
import { Ionicons } from '@expo/vector-icons';

export default function ShopSetup() {
  const [name, setName] = useState('');
  const [address, setAddress] = useState('');
  const [phone, setPhone] = useState('');
  const [description, setDescription] = useState('');
  const [openingHours, setOpeningHours] = useState('6:00 AM - 9:00 PM');
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const handleSubmit = async () => {
    if (!name.trim() || !address.trim() || !phone.trim()) {
      Alert.alert('Error', 'Please fill all required fields');
      return;
    }

    setLoading(true);
    try {
      const shopData = {
        name: name.trim(),
        address: address.trim(),
        phone: phone.trim(),
        description: description.trim(),
        opening_hours: openingHours,
        location: {
          type: 'Point',
          coordinates: [77.5946, 12.9716] // Default Bangalore coordinates
        },
        delivery_radius: 5.0,
        photos: [],
        is_active: true
      };

      await api.createShop(shopData);
      Alert.alert('Success', 'Shop created! Waiting for admin approval.');
      router.replace('/vendor/dashboard');
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to create shop');
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView 
      style={styles.container} 
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView contentContainerStyle={styles.scrollContent}>
        <View style={styles.header}>
          <Ionicons name="storefront" size={64} color="#27AE60" />
          <Text style={styles.title}>Setup Your Shop</Text>
          <Text style={styles.subtitle}>Tell us about your dairy shop</Text>
        </View>

        <View style={styles.form}>
          <Text style={styles.label}>Shop Name *</Text>
          <TextInput
            style={styles.input}
            placeholder="e.g., Fresh Milk Corner"
            value={name}
            onChangeText={setName}
          />

          <Text style={styles.label}>Address *</Text>
          <TextInput
            style={[styles.input, styles.textArea]}
            placeholder="Full shop address"
            value={address}
            onChangeText={setAddress}
            multiline
            numberOfLines={3}
          />

          <Text style={styles.label}>Contact Number *</Text>
          <TextInput
            style={styles.input}
            placeholder="Shop contact number"
            keyboardType="phone-pad"
            value={phone}
            onChangeText={setPhone}
          />

          <Text style={styles.label}>Description</Text>
          <TextInput
            style={[styles.input, styles.textArea]}
            placeholder="Brief description of your shop"
            value={description}
            onChangeText={setDescription}
            multiline
            numberOfLines={3}
          />

          <Text style={styles.label}>Opening Hours</Text>
          <TextInput
            style={styles.input}
            placeholder="e.g., 6:00 AM - 9:00 PM"
            value={openingHours}
            onChangeText={setOpeningHours}
          />

          <TouchableOpacity 
            style={[styles.button, loading && styles.buttonDisabled]}
            onPress={handleSubmit}
            disabled={loading}
          >
            {loading ? (
              <ActivityIndicator color="#fff" />
            ) : (
              <Text style={styles.buttonText}>Create Shop</Text>
            )}
          </TouchableOpacity>

          <Text style={styles.note}>
            Note: Your shop will be reviewed by admin before it goes live
          </Text>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F7FA',
  },
  scrollContent: {
    flexGrow: 1,
    padding: 24,
    paddingTop: 60,
  },
  header: {
    alignItems: 'center',
    marginBottom: 40,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#2C3E50',
    marginTop: 16,
  },
  subtitle: {
    fontSize: 14,
    color: '#7F8C8D',
    marginTop: 8,
  },
  form: {
    flex: 1,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#2C3E50',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    marginBottom: 20,
    borderWidth: 1,
    borderColor: '#E1E8ED',
  },
  textArea: {
    height: 100,
    textAlignVertical: 'top',
  },
  button: {
    backgroundColor: '#27AE60',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    marginTop: 8,
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
  },
  note: {
    fontSize: 12,
    color: '#95A5A6',
    textAlign: 'center',
    marginTop: 16,
    fontStyle: 'italic',
  },
});
