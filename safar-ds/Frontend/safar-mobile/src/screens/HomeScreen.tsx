import React, { useState, useEffect } from 'react';
import {
  View,
  ScrollView,
  Text,
  StyleSheet,
  TouchableOpacity,
  RefreshControl,
} from 'react-native';
import { useAppContext } from '../context/AppContext';
import { Card, DataDisplay, ErrorMessage, LoadingOverlay } from '../components/CommonComponents';
import apiService from '../services/api';
import { LOADING_STATES, ERROR_MESSAGES } from '../utils/constants';
import { getErrorMessage } from '../utils/helpers';

interface HomeScreenProps {
  navigation: any;
}

export const HomeScreen: React.FC<HomeScreenProps> = ({ navigation }) => {
  const { setLoadingState, setError, loadingState, error, clearError } = useAppContext();
  const [currentPrice, setCurrentPrice] = useState<any>(null);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoadingState(LOADING_STATES.LOADING);
      setError(null);

      // Check API connectivity
      const isConnected = await apiService.healthCheck();
      if (!isConnected) {
        throw new Error(ERROR_MESSAGES.NETWORK_ERROR);
      }

      // Fetch current price
      const priceData = await apiService.getCurrentPrice();
      setCurrentPrice(priceData);
      setLoadingState(LOADING_STATES.SUCCESS);
    } catch (err) {
      const errorMsg = getErrorMessage(err);
      setError({
        message: errorMsg,
        data: err,
      });
      setLoadingState(LOADING_STATES.ERROR);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await fetchData();
    setRefreshing(false);
  };

  const navigateToScreen = (screenName: string) => {
    navigation.navigate(screenName);
  };

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
    >
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Safar AI</Text>
        <Text style={styles.headerSubtitle}>Price Prediction & Insights</Text>
      </View>

      {error && (
        <ErrorMessage
          message={error.message}
          onDismiss={clearError}
          onRetry={fetchData}
        />
      )}

      {currentPrice && !error && (
        <Card>
          <Text style={styles.sectionTitle}>Current Price</Text>
          <DataDisplay
            label="Price"
            value={`$${currentPrice.price?.toFixed(2) || 'N/A'}`}
          />
          <DataDisplay
            label="Last Updated"
            value={currentPrice.timestamp || 'N/A'}
          />
        </Card>
      )}

      <View style={styles.navigationGrid}>
        <TouchableOpacity
          style={styles.navCard}
          onPress={() => navigateToScreen('PricePrediction')}
        >
          <Text style={styles.navCardIcon}>📈</Text>
          <Text style={styles.navCardTitle}>Price Prediction</Text>
          <Text style={styles.navCardSubtitle}>Predict future prices</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.navCard}
          onPress={() => navigateToScreen('UserClassification')}
        >
          <Text style={styles.navCardIcon}>👤</Text>
          <Text style={styles.navCardTitle}>Classification</Text>
          <Text style={styles.navCardSubtitle}>User classification</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.navCard}
          onPress={() => navigateToScreen('BudgetForecast')}
        >
          <Text style={styles.navCardIcon}>💰</Text>
          <Text style={styles.navCardTitle}>Budget Forecast</Text>
          <Text style={styles.navCardSubtitle}>Financial planning</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.navCard}
          onPress={() => navigateToScreen('Tips')}
        >
          <Text style={styles.navCardIcon}>💡</Text>
          <Text style={styles.navCardTitle}>Tips</Text>
          <Text style={styles.navCardSubtitle}>Personalized advice</Text>
        </TouchableOpacity>
      </View>

      <LoadingOverlay visible={loadingState === LOADING_STATES.LOADING} />
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F8F9FA',
  },
  header: {
    backgroundColor: '#007AFF',
    paddingVertical: 24,
    paddingHorizontal: 16,
    paddingTop: 40,
  },
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: 'white',
    marginBottom: 4,
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#E8E8E8',
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
    marginBottom: 12,
  },
  navigationGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    paddingHorizontal: 8,
    paddingVertical: 16,
  },
  navCard: {
    width: '48%',
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    margin: '1%',
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 3,
    elevation: 3,
  },
  navCardIcon: {
    fontSize: 32,
    marginBottom: 8,
  },
  navCardTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
    textAlign: 'center',
    marginBottom: 4,
  },
  navCardSubtitle: {
    fontSize: 12,
    color: '#999',
    textAlign: 'center',
  },
});
