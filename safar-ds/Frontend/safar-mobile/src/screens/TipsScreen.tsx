import React, { useState, useEffect, useCallback } from 'react';
import {
  View,
  ScrollView,
  Text,
  StyleSheet,
  TextInput,
  TouchableOpacity,
  RefreshControl,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { useAppContext } from '../context/AppContext';
import { Card, DataDisplay, ErrorMessage, LoadingOverlay } from '../components/CommonComponents';
import apiService from '../services/api';
import { LOADING_STATES } from '../utils/constants';
import { getErrorMessage } from '../utils/helpers';

interface TipsScreenProps {
  navigation: any;
}

export const TipsScreen: React.FC<TipsScreenProps> = ({ navigation }) => {
  const { setLoadingState, setError, loadingState, error, clearError } = useAppContext();
  const [userProfile, setUserProfile] = useState('');
  const [tips, setTips] = useState<any>(null);
  const [refreshing, setRefreshing] = useState(false);

  const fetchTips = useCallback(async () => {
    if (!userProfile.trim()) {
      return;
    }

    try {
      setLoadingState(LOADING_STATES.LOADING);
      setError(null);

      const tipsData = await apiService.getPersonalizedTips({
        profile: userProfile,
      });

      setTips(tipsData);
      setLoadingState(LOADING_STATES.SUCCESS);
    } catch (err) {
      const errorMsg = getErrorMessage(err);
      setError({
        message: errorMsg,
        data: err,
      });
      setLoadingState(LOADING_STATES.ERROR);
    }
  }, [userProfile, setLoadingState, setError]);

  const handleGetTips = () => {
    fetchTips();
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await fetchTips();
    setRefreshing(false);
  };

  return (
    <KeyboardAvoidingView
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      style={styles.container}
    >
      <ScrollView
        style={styles.scrollView}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Personalized Tips</Text>
          <Text style={styles.headerSubtitle}>
            Get tips tailored to your profile
          </Text>
        </View>

        {error && (
          <ErrorMessage
            message={error.message}
            onDismiss={clearError}
            onRetry={handleGetTips}
          />
        )}

        <Card>
          <Text style={styles.label}>User Profile (Optional)</Text>
          <TextInput
            style={[styles.input, styles.textArea]}
            placeholder="Describe your profile or leave empty for general tips"
            value={userProfile}
            onChangeText={setUserProfile}
            editable={loadingState !== LOADING_STATES.LOADING}
            multiline
            numberOfLines={4}
          />

          <TouchableOpacity
            style={[
              styles.button,
              loadingState === LOADING_STATES.LOADING && styles.buttonDisabled,
            ]}
            onPress={handleGetTips}
            disabled={loadingState === LOADING_STATES.LOADING}
          >
            <Text style={styles.buttonText}>Get Personalized Tips</Text>
          </TouchableOpacity>
        </Card>

        {tips && !error && (
          <>
            {tips.tips && Array.isArray(tips.tips) && (
              <Card>
                <Text style={styles.sectionTitle}>Recommended Tips</Text>
                {tips.tips.map((tip: any, index: number) => (
                  <View key={index} style={styles.tipItem}>
                    <Text style={styles.tipNumber}>{index + 1}</Text>
                    <View style={styles.tipContent}>
                      {tip.title && (
                        <Text style={styles.tipTitle}>{tip.title}</Text>
                      )}
                      {tip.description && (
                        <Text style={styles.tipDescription}>
                          {tip.description}
                        </Text>
                      )}
                      {tip.impact && (
                        <Text style={styles.tipImpact}>
                          Impact: {tip.impact}
                        </Text>
                      )}
                    </View>
                  </View>
                ))}
              </Card>
            )}

            {tips.summary && (
              <Card>
                <Text style={styles.sectionTitle}>Summary</Text>
                <Text style={styles.summaryText}>{tips.summary}</Text>
              </Card>
            )}
          </>
        )}

        <LoadingOverlay
          visible={loadingState === LOADING_STATES.LOADING}
          message="Generating tips..."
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
  textArea: {
    textAlignVertical: 'top',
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
  tipItem: {
    flexDirection: 'row',
    marginVertical: 12,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#EEE',
  },
  tipNumber: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#007AFF',
    marginRight: 12,
    minWidth: 30,
  },
  tipContent: {
    flex: 1,
  },
  tipTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    marginBottom: 4,
  },
  tipDescription: {
    fontSize: 14,
    color: '#666',
    marginBottom: 4,
    lineHeight: 20,
  },
  tipImpact: {
    fontSize: 12,
    color: '#999',
    fontStyle: 'italic',
  },
  summaryText: {
    fontSize: 14,
    color: '#333',
    lineHeight: 22,
  },
});
