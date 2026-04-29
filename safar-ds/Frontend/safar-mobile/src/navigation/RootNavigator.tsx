import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';

import { HomeScreen } from '../screens/HomeScreen';
import { PricePredictionScreen } from '../screens/PricePredictionScreen';
import { UserClassificationScreen } from '../screens/UserClassificationScreen';
import { BudgetForecastScreen } from '../screens/BudgetForecastScreen';
import { TipsScreen } from '../screens/TipsScreen';

const Stack = createNativeStackNavigator();
const Tab = createBottomTabNavigator();

const HomeStack = () => {
  return (
    <Stack.Navigator
      screenOptions={{
        headerShown: false,
        animationEnabled: true,
      }}
    >
      <Stack.Screen name="HomeBase" component={HomeScreen} />
      <Stack.Screen name="PricePrediction" component={PricePredictionScreen} />
      <Stack.Screen
        name="UserClassification"
        component={UserClassificationScreen}
      />
      <Stack.Screen name="BudgetForecast" component={BudgetForecastScreen} />
    </Stack.Navigator>
  );
};

export const RootNavigator = () => {
  return (
    <NavigationContainer>
      <Tab.Navigator
        screenOptions={({ route }) => ({
          headerShown: false,
          tabBarActiveTintColor: '#007AFF',
          tabBarInactiveTintColor: '#999',
          tabBarStyle: {
            borderTopColor: '#EEE',
            backgroundColor: '#FFF',
          },
          tabBarLabelStyle: {
            fontSize: 12,
            fontWeight: '500',
          },
        })}
      >
        <Tab.Screen
          name="Home"
          component={HomeStack}
          options={{
            title: 'Home',
            tabBarLabel: 'Home',
            tabBarIcon: ({ color }) => (
              <Text style={{ fontSize: 20, color }}>🏠</Text>
            ),
          }}
        />
        <Tab.Screen
          name="Tips"
          component={TipsScreen}
          options={{
            title: 'Tips',
            tabBarLabel: 'Tips',
            tabBarIcon: ({ color }) => (
              <Text style={{ fontSize: 20, color }}>💡</Text>
            ),
          }}
        />
      </Tab.Navigator>
    </NavigationContainer>
  );
};

// For the Text component used in tab icons
import { Text } from 'react-native';
