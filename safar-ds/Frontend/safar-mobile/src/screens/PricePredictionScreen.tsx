import React, { useState, useCallback } from 'react';
import {
  View,
  ScrollView,
  Text,
  StyleSheet,
  TextInput,
  TouchableOpacity,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { useAppContext } from '../context/AppContext';
import { Card, DataDisplay, ErrorMessage, LoadingOverlay } from '../components/CommonComponents';
import apiService from '../services/api';
import { LOADING_STATES } from '../utils/constants';
import { getErrorMessage } from '../utils/helpers';

interface PricePredictionScreenProps {
  navigation: any;
}

export const PricePredictionScreen: React.FC<PricePredictionScreenProps> = ({
  navigation,
}) => {
  const { setLoadingState, setError, loadingState, error, clearError } = useAppContext();
  const [priceInput, setPriceInput] = useState('');
  const [prediction, setPrediction] = useState<any>(null);

  const handlePredict = useCallback(async () => {
    if (!priceInput.trim()) {
      setError({
        message: 'Please enter a price value',
      });
      return;
    }

    try {
      setLoadingState(LOADING_STATES.LOADING);
      setError(null);

      const predictionData = await apiService.predictPrice({
        current_price: parseFloat(priceInput),
      });

      setPrediction(predictionData);
      setLoadingState(LOADING_STATES.SUCCESS);
    } catch (err) {
      const errorMsg = getErrorMessage(err);
      setError({
        message: errorMsg,
        data: err,
      });
      setLoadingState(LOADING_STATES.ERROR);
    }
  }, [priceInput, setLoadingState, setError]);

  return (
    <KeyboardAvoidingView
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      style={styles.container}
    >
      <ScrollView style={styles.scrollView}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Price Prediction</Text>
          <Text style={styles.headerSubtitle}>
            Predict future price trends based on current price
          </Text>
        </View>

        {error && (
          <ErrorMessage
            message={error.message}
            onDismiss={clearError}
            onRetry={handlePredict}
          />
        )}

        <Card>
          <Text style={styles.label}>Enter Current Price</Text>
          <TextInput
            style={styles.input}
            placeholder="Enter price (e.g., 100.50)"
            keyboardType="decimal-pad"
            value={priceInput}
            onChangeText={setPriceInput}
            editable={loadingState !== LOADING_STATES.LOADING}
          />
          <TouchableOpacity
            style={[
              styles.button,
              loadingState === LOADING_STATES.LOADING && styles.buttonDisabled,
            ]}
            onPress={handlePredict}
            disabled={loadingState === LOADING_STATES.LOADING}
          >
            <Text style={styles.buttonText}>Predict Price</Text>
          </TouchableOpacity>
        </Card>

        {prediction && !error && (
          <Card>
            <Text style={styles.sectionTitle}>Prediction Results</Text>
            {prediction.predicted_price !== undefined && (
              <DataDisplay
                label="Predicted Price"
                value={`$${prediction.predicted_price.toFixed(2)}`}
              />
            )}
            {prediction.change !== undefined && (
              <DataDisplay
                label="Expected Change"
                value={`${(prediction.change * 100).toFixed(2)}%`}
              />
            )}
            {prediction.confidence !== undefined && (
              <DataDisplay
                label="Confidence"
                value={`${(prediction.confidence * 100).toFixed(2)}%`}
              />
            )}
            {prediction.timestamp && (
              <DataDisplay label="Prediction Time" value={prediction.timestamp} />
            )}
          </Card>
        )}

        <LoadingOverlay
          visible={loadingState === LOADING_STATES.LOADING}
          message="Generating prediction..."
        />
      </ScrollView>
    </KeyboardAvoidingView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F8F9FA',
  },
  scrollView: {
    flex: 1,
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
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    marginBottom: 8,
  },
  input: {
    borderWidth: 1,
    borderColor: '#DDD',
    borderRadius: 8,
    paddingHorizontal: 12,
    paddingVertical: 10,
    marginBottom: 16,
    fontSize: 16,
    backgroundColor: '#F9F9F9',
  },
  button: {
    backgroundColor: '#007AFF',
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: '600',
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
    marginBottom: 12,
  },
});
