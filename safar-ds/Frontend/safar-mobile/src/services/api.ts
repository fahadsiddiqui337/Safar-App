import axios, { AxiosInstance, AxiosError } from 'axios';

const API_BASE_URL = process.env.API_BASE_URL || 'http://localhost:5000';
const API_TIMEOUT = parseInt(process.env.API_TIMEOUT || '10000', 10);

export interface ApiError {
  message: string;
  code?: string;
  status?: number;
  data?: any;
}

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: API_TIMEOUT,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        const apiError: ApiError = {
          message: error.message,
          status: error.response?.status,
        };

        if (error.response?.data) {
          apiError.data = error.response.data;
        }

        return Promise.reject(apiError);
      }
    );
  }

  // Price endpoints
  async getCurrentPrice(): Promise<any> {
    try {
      const response = await this.client.get('/api/price/current');
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  async predictPrice(params?: any): Promise<any> {
    try {
      const response = await this.client.get('/api/price/predict', { params });
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // User classification endpoint
  async classifyUser(userData: any): Promise<any> {
    try {
      const response = await this.client.post('/api/user/classify', userData);
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Budget forecast endpoint
  async getBudgetForecast(userData?: any): Promise<any> {
    try {
      const response = await this.client.post('/api/user/budget-forecast', userData || {});
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Personalized tips endpoint
  async getPersonalizedTips(userData?: any): Promise<any> {
    try {
      const response = await this.client.post('/api/tips/personalized', userData || {});
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Health check
  async healthCheck(): Promise<boolean> {
    try {
      const response = await this.client.get('/health', { timeout: 5000 });
      return response.status === 200;
    } catch (error) {
      return false;
    }
  }

  private handleError(error: any): ApiError {
    if (error.isAxiosError) {
      const axiosError = error as AxiosError;
      return {
        message: axiosError.message,
        status: axiosError.response?.status,
        data: axiosError.response?.data,
      };
    }

    if (error instanceof Error) {
      return {
        message: error.message,
      };
    }

    return {
      message: 'An unknown error occurred',
    };
  }
}

export default new ApiService();
