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

interface BudgetForecastScreenProps {
  navigation: any;
}

export const BudgetForecastScreen: React.FC<BudgetForecastScreenProps> = ({
  navigation,
}) => {
  const { setLoadingState, setError, loadingState, error, clearError } = useAppContext();
  const [currentBudgetInput, setCurrentBudgetInput] = useState('');
  const [monthsInput, setMonthsInput] = useState('');
  const [forecastResult, setForecastResult] = useState<any>(null);

  const handleForecast = useCallback(async () => {
    if (!currentBudgetInput.trim() || !monthsInput.trim()) {
      setError({
        message: 'Please fill in all fields',
      });
      return;
    }

    try {
      setLoadingState(LOADING_STATES.LOADING);
      setError(null);

      const result = await apiService.getBudgetForecast({
        current_budget: parseFloat(currentBudgetInput),
        months: parseInt(monthsInput, 10),
      });

      setForecastResult(result);
      setLoadingState(LOADING_STATES.SUCCESS);
    } catch (err) {
      const errorMsg = getErrorMessage(err);
      setError({
        message: errorMsg,
        data: err,
      });
      setLoadingState(LOADING_STATES.ERROR);
    }
  }, [currentBudgetInput, monthsInput, setLoadingState, setError]);

  return (
    <KeyboardAvoidingView
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      style={styles.container}
    >
      <ScrollView style={styles.scrollView}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Budget Forecast</Text>
          <Text style={styles.headerSubtitle}>
            Forecast your budget for financial planning
          </Text>
        </View>

        {error && (
          <ErrorMessage
            message={error.message}
            onDismiss={clearError}
            onRetry={handleForecast}
          />
        )}

        <Card>
          <Text style={styles.label}>Current Monthly Budget ($)</Text>
          <TextInput
            style={styles.input}
            placeholder="Enter current budget"
            keyboardType="decimal-pad"
            value={currentBudgetInput}
            onChangeText={setCurrentBudgetInput}
            editable={loadingState !== LOADING_STATES.LOADING}
          />

          <Text style={styles.label}>Forecast Period (months)</Text>
          <TextInput
            style={styles.input}
            placeholder="Enter number of months"
            keyboardType="number-pad"
            value={monthsInput}
            onChangeText={setMonthsInput}
            editable={loadingState !== LOADING_STATES.LOADING}
          />

          <TouchableOpacity
            style={[
              styles.button,
              loadingState === LOADING_STATES.LOADING && styles.buttonDisabled,
            ]}
            onPress={handleForecast}
            disabled={loadingState === LOADING_STATES.LOADING}
          >
            <Text style={styles.buttonText}>Generate Forecast</Text>
          </TouchableOpacity>
        </Card>

        {forecastResult && !error && (
          <Card>
            <Text style={styles.sectionTitle}>Forecast Results</Text>
            {forecastResult.projected_budget !== undefined && (
              <DataDisplay
                label="Projected Budget"
                value={`$${forecastResult.projected_budget.toFixed(2)}`}
              />
            )}
            {forecastResult.total_savings !== undefined && (
              <DataDisplay
                label="Total Savings"
                value={`$${forecastResult.total_savings.toFixed(2)}`}
              />
            )}
            {forecastResult.growth_rate !== undefined && (
              <DataDisplay
                label="Growth Rate"
                value={`${(forecastResult.growth_rate * 100).toFixed(2)}%`}
              />
            )}
            {forecastResult.confidence !== undefined && (
              <DataDisplay
                label="Forecast Confidence"
                value={`${(forecastResult.confidence * 100).toFixed(2)}%`}
              />
            )}
          </Card>
        )}

        {forecastResult?.monthly_breakdown && (
          <Card>
            <Text style={styles.sectionTitle}>Monthly Breakdown</Text>
            {forecastResult.monthly_breakdown.map(
              (item: any, index: number) => (
                <DataDisplay
                  key={index}
                  label={`Month ${index + 1}`}
                  value={`$${item.toFixed(2)}`}
                />
              )
            )}
          </Card>
        )}

        <LoadingOverlay
          visible={loadingState === LOADING_STATES.LOADING}
          message="Generating forecast..."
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
    marginTop: 12,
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
    marginTop: 8,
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
