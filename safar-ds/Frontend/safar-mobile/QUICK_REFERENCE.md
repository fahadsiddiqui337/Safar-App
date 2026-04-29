# Quick Reference Card

## Essential Commands

```bash
# Installation & Setup
npm install                   # Install dependencies
npm start                    # Start Metro bundler
npm run android             # Run on Android
npm run ios                 # Run on iOS
npm run reset               # Reset Metro cache

# Development
npx tsc --noEmit           # Check TypeScript
npm test                   # Run tests
npm run lint               # Run linter
```

## API Quick Reference

```typescript
import apiService from '../services/api';

// Current Price
const price = await apiService.getCurrentPrice();
// { price: number, timestamp: string }

// Predict Price
const prediction = await apiService.predictPrice({ current_price: 100 });
// { predicted_price, change, confidence, timestamp }

// Classify User
const classification = await apiService.classifyUser({ spending: 50000, age: 35 });
// { category, segment, risk_score, recommendation }

// Budget Forecast
const forecast = await apiService.getBudgetForecast({ current_budget: 5000, months: 12 });
// { projected_budget, total_savings, growth_rate, confidence, monthly_breakdown }

// Personalized Tips
const tips = await apiService.getPersonalizedTips({ profile: "description" });
// { tips: Array<{title, description, impact}>, summary }
```

## Context API Quick Reference

```typescript
import { useAppContext } from '../context/AppContext';

export const MyComponent = () => {
  const {
    loadingState,      // LOADING, SUCCESS, ERROR, IDLE
    error,             // { message, data, status }
    isConnected,       // boolean
    userData,          // any
    setLoadingState,   // (state: string) => void
    setError,          // (error: ApiError | null) => void
    setIsConnected,    // (connected: boolean) => void
    setUserData,       // (data: any) => void
    clearError,        // () => void
  } = useAppContext();
};
```

## Common Component Pattern

```typescript
const [data, setData] = useState<any>(null);
const { setLoadingState, setError, clearError } = useAppContext();

const fetchData = async () => {
  try {
    setLoadingState(LOADING_STATES.LOADING);
    setError(null);
    
    const result = await apiService.someMethod();
    setData(result);
    setLoadingState(LOADING_STATES.SUCCESS);
  } catch (err) {
    setError({
      message: getErrorMessage(err),
      data: err,
    });
    setLoadingState(LOADING_STATES.ERROR);
  }
};
```

## Environment Variables

```env
# .env
API_BASE_URL=http://localhost:5000      # Flask backend URL
API_TIMEOUT=10000                       # Request timeout (ms)
ENABLE_LOGGING=true                     # Enable debug logging
```

### Platform-Specific URLs
- Android Emulator: `http://10.0.2.2:5000`
- iOS Simulator: `http://localhost:5000`
- Physical Device: `http://192.168.1.x:5000`

## Navigation Quick Reference

```typescript
// Navigate to screen
navigation.navigate('ScreenName', { param: value });

// Go back
navigation.goBack();

// Reset to screen
navigation.reset({
  index: 0,
  routes: [{ name: 'ScreenName' }],
});

// In screen
interface MyScreenProps {
  navigation: any;
}
export const MyScreen: React.FC<MyScreenProps> = ({ navigation }) => {
  return (
    <Button
      title="Go"
      onPress={() => navigation.navigate('Other')}
    />
  );
};
```

## Styling Quick Reference

```typescript
import { StyleSheet } from 'react-native';

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 16,
    backgroundColor: '#F8F9FA',
  },
  header: {
    backgroundColor: '#007AFF',
    paddingVertical: 24,
    paddingHorizontal: 16,
  },
  button: {
    backgroundColor: '#007AFF',
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  text: {
    fontSize: 16,
    color: '#333',
    fontWeight: '600',
  },
});
```

## Helper Functions

```typescript
import { getErrorMessage, formatCurrency, isNetworkError } from '../utils/helpers';

// Get user-friendly error message
const msg = getErrorMessage(error);

// Format as currency
const formatted = formatCurrency(1234.56); // $1,234.56

// Check if network error
if (isNetworkError(error)) {
  // Handle network error
}
```

## File Structure Quick View

```
safar-mobile/
├── src/
│   ├── screens/          # Page components
│   ├── services/api.ts   # API calls
│   ├── components/       # Reusable components
│   ├── context/          # Global state
│   ├── navigation/       # Navigation setup
│   └── utils/            # Helpers & constants
├── App.tsx               # Main app
├── .env                  # Config
├── package.json          # Dependencies
└── README.md             # Docs
```

## Common Issues & Quick Fixes

| Issue | Fix |
|-------|-----|
| App won't start | `npm run reset` |
| API not working | Check .env API_BASE_URL |
| Android can't reach API | Use `10.0.2.2:5000` |
| Module not found | Check import path |
| Context error | Check AppProvider wrapping |
| Metro error | Restart with `npm start` |

## Debugging Shortcuts

```typescript
// Log state changes
console.log('Context:', { loadingState, error });

// Test API endpoint
// curl http://localhost:5000/api/price/current

// Check component render
console.log('MyComponent rendered');

// Debug props
console.log('Props:', props);
```

## TypeScript Interfaces Quick Reference

```typescript
// Screen props
interface MyScreenProps {
  navigation: any;
  route?: { params?: any };
}

// Component props
interface MyComponentProps {
  title: string;
  onPress: () => void;
  disabled?: boolean;
}

// API response
interface ApiResponse {
  data: any;
  timestamp?: string;
  status?: 'success' | 'error';
}

// Context value
interface AppContextType {
  loadingState: string;
  error: ApiError | null;
  isConnected: boolean;
  userData: any;
  setLoadingState: (state: string) => void;
  setError: (error: ApiError | null) => void;
  setIsConnected: (connected: boolean) => void;
  setUserData: (data: any) => void;
  clearError: () => void;
}
```

## Keyboard Handling

```typescript
import { KeyboardAvoidingView, Platform } from 'react-native';

<KeyboardAvoidingView
  behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
  style={{ flex: 1 }}
>
  {/* Content */}
</KeyboardAvoidingView>
```

## Input Validation Examples

```typescript
const handleInput = (text: string) => {
  // Validate not empty
  if (!text.trim()) {
    setError({ message: 'Field cannot be empty' });
    return;
  }

  // Validate number
  if (isNaN(parseFloat(text))) {
    setError({ message: 'Please enter a valid number' });
    return;
  }

  // Validate range
  const num = parseFloat(text);
  if (num < 0 || num > 1000000) {
    setError({ message: 'Value must be between 0 and 1,000,000' });
    return;
  }

  setInputValue(text);
};
```

## State Update Pattern

```typescript
// ✅ CORRECT
const [state, setState] = useState(initialValue);

const updateState = useCallback(() => {
  setState(newValue);
}, [dependency]);

// ✅ Use context for global state
const { userData, setUserData } = useAppContext();

// ✅ Batch updates if needed
setLoadingState(LOADING_STATES.LOADING);
setError(null);
setData(newData);
```

## Performance Tips Quick List

1. Use `useCallback` for event handlers
2. Use `useMemo` for expensive computations
3. Use `React.memo` for component memoization
4. Lazy load screens with `React.lazy`
5. Use FlatList for long lists
6. Debounce search/filter inputs
7. Cache API responses

---

**Keep this card handy while developing!** 🚀

For detailed info, see:
- README.md - Full documentation
- DEVELOPER_GUIDE.md - Best practices
- API_INTEGRATION.md - API details
- SETUP.md - Setup instructions
