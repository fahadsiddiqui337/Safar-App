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

interface UserClassificationScreenProps {
  navigation: any;
}

export const UserClassificationScreen: React.FC<UserClassificationScreenProps> = ({
  navigation,
}) => {
  const { setLoadingState, setError, loadingState, error, clearError } = useAppContext();
  const [spendingInput, setSpendingInput] = useState('');
  const [ageInput, setAgeInput] = useState('');
  const [classificationResult, setClassificationResult] = useState<any>(null);

  const handleClassify = useCallback(async () => {
    if (!spendingInput.trim() || !ageInput.trim()) {
      setError({
        message: 'Please fill in all fields',
      });
      return;
    }

    try {
      setLoadingState(LOADING_STATES.LOADING);
      setError(null);

      const result = await apiService.classifyUser({
        spending: parseFloat(spendingInput),
        age: parseInt(ageInput, 10),
      });

      setClassificationResult(result);
      setLoadingState(LOADING_STATES.SUCCESS);
    } catch (err) {
      const errorMsg = getErrorMessage(err);
      setError({
        message: errorMsg,
        data: err,
      });
      setLoadingState(LOADING_STATES.ERROR);
    }
  }, [spendingInput, ageInput, setLoadingState, setError]);

  return (
    <KeyboardAvoidingView
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      style={styles.container}
    >
      <ScrollView style={styles.scrollView}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>User Classification</Text>
          <Text style={styles.headerSubtitle}>
            Classify users based on spending habits
          </Text>
        </View>

        {error && (
          <ErrorMessage
            message={error.message}
            onDismiss={clearError}
            onRetry={handleClassify}
          />
        )}

        <Card>
          <Text style={styles.label}>Annual Spending ($)</Text>
          <TextInput
            style={styles.input}
            placeholder="Enter annual spending"
            keyboardType="decimal-pad"
            value={spendingInput}
            onChangeText={setSpendingInput}
            editable={loadingState !== LOADING_STATES.LOADING}
          />

          <Text style={styles.label}>Age (years)</Text>
          <TextInput
            style={styles.input}
            placeholder="Enter age"
            keyboardType="number-pad"
            value={ageInput}
            onChangeText={setAgeInput}
            editable={loadingState !== LOADING_STATES.LOADING}
          />

          <TouchableOpacity
            style={[
              styles.button,
              loadingState === LOADING_STATES.LOADING && styles.buttonDisabled,
            ]}
            onPress={handleClassify}
            disabled={loadingState === LOADING_STATES.LOADING}
          >
            <Text style={styles.buttonText}>Classify User</Text>
          </TouchableOpacity>
        </Card>

        {classificationResult && !error && (
          <Card>
            <Text style={styles.sectionTitle}>Classification Result</Text>
            {classificationResult.category && (
              <DataDisplay
                label="User Category"
                value={classificationResult.category}
              />
            )}
            {classificationResult.segment && (
              <DataDisplay
                label="Market Segment"
                value={classificationResult.segment}
              />
            )}
            {classificationResult.risk_score !== undefined && (
              <DataDisplay
                label="Risk Score"
                value={`${(classificationResult.risk_score * 100).toFixed(2)}%`}
              />
            )}
            {classificationResult.recommendation && (
              <View style={styles.recommendationBox}>
                <Text style={styles.recommendationLabel}>Recommendation</Text>
                <Text style={styles.recommendationText}>
                  {classificationResult.recommendation}
                </Text>
              </View>
            )}
          </Card>
        )}

        <LoadingOverlay
          visible={loadingState === LOADING_STATES.LOADING}
          message="Classifying user..."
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
  recommendationBox: {
    backgroundColor: '#F0F8FF',
    borderLeftColor: '#007AFF',
    borderLeftWidth: 4,
    padding: 12,
    marginTop: 12,
    borderRadius: 6,
  },
  recommendationLabel: {
    fontSize: 12,
    fontWeight: '600',
    color: '#007AFF',
    marginBottom: 4,
  },
  recommendationText: {
    fontSize: 14,
    color: '#333',
    lineHeight: 20,
  },
});
