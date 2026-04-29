# API Integration Guide

This guide explains how the app communicates with the Safar AI Flask backend.

## API Service Architecture

The app uses a centralized API service (`src/services/api.ts`) for all backend communication.

### API Service Features

- **Axios-based HTTP client** with configurable timeout
- **Error handling** with standardized error responses
- **Request/Response interceptors** for logging and error handling
- **Type-safe responses** using TypeScript interfaces
- **Health check endpoint** for connectivity verification

## API Endpoints

### 1. Current Price
**Endpoint:** `GET /api/price/current`

Retrieves the current price data.

```typescript
const data = await apiService.getCurrentPrice();
// Returns: { price: number, timestamp: string }
```

### 2. Price Prediction
**Endpoint:** `GET /api/price/predict`

Predicts future prices based on current price.

```typescript
const prediction = await apiService.predictPrice({
  current_price: 100.50
});
// Returns: { 
//   predicted_price: number, 
//   change: number, 
//   confidence: number,
//   timestamp: string 
// }
```

### 3. User Classification
**Endpoint:** `POST /api/user/classify`

Classifies users based on spending patterns and demographics.

```typescript
const classification = await apiService.classifyUser({
  spending: 50000,
  age: 35
});
// Returns: { 
//   category: string, 
//   segment: string, 
//   risk_score: number,
//   recommendation: string 
// }
```

### 4. Budget Forecast
**Endpoint:** `POST /api/user/budget-forecast`

Generates budget forecasts for financial planning.

```typescript
const forecast = await apiService.getBudgetForecast({
  current_budget: 5000,
  months: 12
});
// Returns: { 
//   projected_budget: number, 
//   total_savings: number, 
//   growth_rate: number,
//   confidence: number,
//   monthly_breakdown: number[]
// }
```

### 5. Personalized Tips
**Endpoint:** `POST /api/tips/personalized`

Provides personalized financial advice.

```typescript
const tips = await apiService.getPersonalizedTips({
  profile: "young professional"
});
// Returns: { 
//   tips: Array<{
//     title: string,
//     description: string,
//     impact: string
//   }>,
//   summary: string
// }
```

### 6. Health Check
**Endpoint:** `GET /health`

Checks if the API is available.

```typescript
const isHealthy = await apiService.healthCheck();
// Returns: boolean
```

## Configuration

### Base URL

Set in `.env` file:

```env
API_BASE_URL=http://localhost:5000
API_TIMEOUT=10000
```

### Platform-Specific URLs

```typescript
// Android Emulator (cannot access localhost)
API_BASE_URL=http://10.0.2.2:5000

// iOS Simulator (can access localhost)
API_BASE_URL=http://localhost:5000

// Physical Device
API_BASE_URL=http://192.168.1.100:5000

// Production
API_BASE_URL=https://api.safar.example.com
```

## Error Handling

The API service provides consistent error handling:

```typescript
interface ApiError {
  message: string;
  code?: string;
  status?: number;
  data?: any;
}
```

### Catching Errors

```typescript
try {
  const data = await apiService.getCurrentPrice();
} catch (error) {
  const errorMsg = getErrorMessage(error);
  console.error(errorMsg);
}
```

### Error Types

- **Network Error**: Connection failure (status undefined)
- **Timeout Error**: Request exceeds 10 seconds
- **Server Error**: 5xx HTTP status codes
- **Client Error**: 4xx HTTP status codes (bad request, not found, etc.)

## Usage in Components

### Example: Using API Service in a Screen

```typescript
import apiService from '../services/api';
import { useAppContext } from '../context/AppContext';

export const MyScreen: React.FC = () => {
  const { setLoadingState, setError } = useAppContext();

  const fetchData = async () => {
    try {
      setLoadingState(LOADING_STATES.LOADING);
      const data = await apiService.getCurrentPrice();
      setData(data);
    } catch (err) {
      setError({
        message: getErrorMessage(err),
        data: err,
      });
    }
  };

  return (
    <View>
      <Button title="Fetch Data" onPress={fetchData} />
    </View>
  );
};
```

## Request/Response Flow

```
Component
    ↓
    └─→ useAppContext() [Get dispatch functions]
    ↓
    └─→ apiService.someMethod()
    ↓
    └─→ Axios HTTP Request
    ↓
    └─→ Flask Backend
    ↓
    └─→ Response / Error
    ↓
    └─→ setLoadingState() / setError()
    ↓
    └─→ Component Re-render
```

## Adding New Endpoints

To add a new API endpoint:

### 1. Add method to API Service

```typescript
// src/services/api.ts
async getNewData(params?: any): Promise<any> {
  try {
    const response = await this.client.post('/api/new/endpoint', params);
    return response.data;
  } catch (error) {
    throw this.handleError(error);
  }
}
```

### 2. Use in Component

```typescript
const result = await apiService.getNewData({ param: value });
```

## Debugging API Requests

### Enable Request Logging

The API service logs errors automatically. For more detailed logging:

```typescript
// In api.ts, add logging interceptor
this.client.interceptors.request.use((config) => {
  console.log('API Request:', config.url, config.data);
  return config;
});
```

### Test Endpoints with curl

```bash
# Current Price
curl http://localhost:5000/api/price/current

# Price Prediction
curl -X GET "http://localhost:5000/api/price/predict?current_price=100"

# Health Check
curl http://localhost:5000/health
```

## Best Practices

1. **Always use try-catch** when calling API methods
2. **Update loading states** before and after API calls
3. **Show meaningful error messages** to users
4. **Implement retry logic** for failed requests
5. **Validate inputs** before sending to API
6. **Handle edge cases** like empty responses
7. **Use TypeScript types** for response data

## Testing

### Unit Testing API Service

```typescript
import apiService from '../services/api';

describe('API Service', () => {
  it('should fetch current price', async () => {
    const data = await apiService.getCurrentPrice();
    expect(data).toHaveProperty('price');
  });
});
```

### Mock API for Testing

```typescript
jest.mock('../services/api', () => ({
  getCurrentPrice: jest.fn().mockResolvedValue({
    price: 100,
    timestamp: '2024-01-01'
  })
}));
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| API not reachable | Check Flask backend is running, verify API_BASE_URL |
| CORS errors | Ensure backend allows requests from app origin |
| Timeout errors | Check network connection, increase API_TIMEOUT if needed |
| 404 errors | Verify endpoint path is correct in API service |
| 500 errors | Check Flask backend logs for server-side errors |

## Performance Optimization

- **Cache responses** where appropriate
- **Debounce frequent requests** to avoid duplicate calls
- **Implement pagination** for large datasets
- **Use background tasks** for non-critical API calls
- **Monitor API response times** using React Native Debugger

---

For more information, see [README.md](./README.md) and [SETUP.md](./SETUP.md).
