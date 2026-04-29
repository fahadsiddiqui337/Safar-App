import React, { createContext, useState, useCallback, useContext } from 'react';
import { ApiError } from '../services/api';
import { LOADING_STATES } from '../utils/constants';

export interface AppContextType {
  // Loading and error state
  loadingState: string;
  error: ApiError | null;
  
  // App state
  isConnected: boolean;
  userData: any;
  
  // Actions
  setLoadingState: (state: string) => void;
  setError: (error: ApiError | null) => void;
  setIsConnected: (connected: boolean) => void;
  setUserData: (data: any) => void;
  clearError: () => void;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [loadingState, setLoadingState] = useState(LOADING_STATES.IDLE);
  const [error, setError] = useState<ApiError | null>(null);
  const [isConnected, setIsConnected] = useState(true);
  const [userData, setUserData] = useState<any>(null);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  const value: AppContextType = {
    loadingState,
    error,
    isConnected,
    userData,
    setLoadingState,
    setError,
    setIsConnected,
    setUserData,
    clearError,
  };

  return (
    <AppContext.Provider value={value}>
      {children}
    </AppContext.Provider>
  );
};

export const useAppContext = (): AppContextType => {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useAppContext must be used within AppProvider');
  }
  return context;
};
