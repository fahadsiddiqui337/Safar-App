# Developer Guide

Quick reference for developers working on the Safar AI mobile app.

## File Organization

```
src/
├── screens/          # Full-page components
├── services/         # API & external services
├── components/       # Reusable UI components
├── context/          # Global state (React Context)
├── navigation/       # Navigation configuration
├── utils/           # Helper functions, constants
└── styles/          # Shared styling (future)
```

## Key Concepts

### State Management
- **Global State**: Use `AppContext` for app-level state
- **Local State**: Use `useState` for component-specific state
- **Side Effects**: Use `useEffect` for API calls and initialization

### Navigation
- **Tab Navigation**: Home and Tips tabs at bottom
- **Stack Navigation**: Nested screens within Home tab
- **Passing Data**: Use route.params for passing data between screens

### API Integration
- All API calls go through `src/services/api.ts`
- Always wrap in try-catch
- Update loading state before/after calls
- Handle errors gracefully

## Common Tasks

### Adding a New Screen

1. **Create screen file** in `src/screens/`:
```typescript
// src/screens/MyNewScreen.tsx
import React from 'react';
import { View, Text } from 'react-native';

export const MyNewScreen: React.FC = () => {
  return (
    <View>
      <Text>My New Screen</Text>
    </View>
  );
};
```

2. **Add to navigation** in `src/navigation/RootNavigator.tsx`:
```typescript
<Stack.Screen name="MyNew" component={MyNewScreen} />
```

3. **Navigate to it** from another screen:
```typescript
navigation.navigate('MyNew');
```

### Adding a New API Endpoint

1. **Add method to API service** (`src/services/api.ts`):
```typescript
async myNewEndpoint(params?: any): Promise<any> {
  try {
    const response = await this.client.get('/api/my/endpoint', { params });
    return response.data;
  } catch (error) {
    throw this.handleError(error);
  }
}
```

2. **Use in component**:
```typescript
const data = await apiService.myNewEndpoint({ param: value });
```

### Adding a Reusable Component

1. **Create in** `src/components/`:
```typescript
// src/components/MyComponent.tsx
interface MyComponentProps {
  title: string;
  onPress: () => void;
}

export const MyComponent: React.FC<MyComponentProps> = ({ title, onPress }) => {
  return (
    <TouchableOpacity onPress={onPress}>
      <Text>{title}</Text>
    </TouchableOpacity>
  );
};
```

2. **Import and use** in screens:
```typescript
import { MyComponent } from '../components/MyComponent';

// In JSX:
<MyComponent title="Click Me" onPress={() => console.log('clicked')} />
```

## Coding Standards

### TypeScript
- Always type component props using interfaces
- Use proper return types for functions
- Avoid `any` type, use `unknown` if needed

### Component Structure
```typescript
interface ComponentProps {
  title: string;
  onPress: () => void;
}

export const MyComponent: React.FC<ComponentProps> = ({ title, onPress }) => {
  const [state, setState] = React.useState('');
  
  React.useEffect(() => {
    // Side effects
  }, []);
  
  const handlePress = () => {
    onPress();
  };
  
  return (
    <View>
      <Text>{title}</Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: { /* ... */ }
});
```

### Naming Conventions
- **Components**: PascalCase (HomeScreen, MyButton)
- **Functions**: camelCase (fetchData, handlePress)
- **Constants**: UPPER_SNAKE_CASE (API_BASE_URL)
- **Files**: Match component name (HomeScreen.tsx)

## Debugging Tips

### Check Network Requests
1. Open React Native Debugger
2. Go to Network tab
3. Make API call
4. Inspect request/response

### View Component Props
```typescript
const { ... } = useAppContext();
console.log('Context:', { loadingState, error });
```

### Check Navigation Issues
Add console log in navigation:
```typescript
<NavigationContainer
  onStateChange={(state) => console.log('Navigation:', state)}
>
  {/* ... */}
</NavigationContainer>
```

### Test API Endpoints
```bash
# From terminal
curl http://localhost:5000/api/price/current
curl -X POST http://localhost:5000/api/user/classify -d '{"spending": 1000, "age": 30}'
```

## Performance Tips

### Optimize Re-renders
```typescript
// Use useCallback to memoize functions
const handlePress = useCallback(() => {
  // Do something
}, [dependency]);

// Use useMemo for expensive computations
const expensiveValue = useMemo(() => {
  return computeExpensiveValue(data);
}, [data]);
```

### Lazy Load Components
```typescript
const MyScreen = React.lazy(() => import('./screens/MyScreen'));
```

### Use FlatList for Lists
```typescript
<FlatList
  data={items}
  renderItem={({ item }) => <ItemComponent item={item} />}
  keyExtractor={item => item.id}
/>
```

## Common Errors & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| "useAppContext must be used within AppProvider" | Context used outside provider | Wrap app with AppProvider |
| "Cannot find module" | Import path wrong | Check file path and extension |
| "Network error" | API unreachable | Check API_BASE_URL and Flask |
| "Type '{}' is not assignable" | TypeScript mismatch | Check interface types |
| "Metro bundler error" | Syntax error in code | Fix error shown in bundler |

## Testing

### Manual Testing Checklist
- [ ] App starts without errors
- [ ] Home screen loads and displays data
- [ ] Each feature screen renders
- [ ] API calls work and display results
- [ ] Error handling shows messages
- [ ] Loading states display
- [ ] Navigation works between screens
- [ ] Pull-to-refresh works
- [ ] Input validation works

### Unit Testing
```bash
npm test
```

## Useful Commands

```bash
# Development
npm start                    # Start Metro bundler
npm run android            # Build and run Android
npm run ios                # Build and run iOS

# Debugging
npm run reset              # Hard reset bundler cache
npx tsc --noEmit          # Check TypeScript errors

# Cleaning
rm -rf node_modules        # Remove dependencies
npm install                # Reinstall dependencies

# Testing
npm test                   # Run test suite
npm test -- --watch       # Run tests in watch mode
```

## File Templates

### Screen Component Template
```typescript
import React, { useState, useEffect } from 'react';
import { View, ScrollView, Text, StyleSheet } from 'react-native';
import { useAppContext } from '../context/AppContext';
import { Card, ErrorMessage, LoadingOverlay } from '../components/CommonComponents';
import apiService from '../services/api';
import { LOADING_STATES } from '../utils/constants';
import { getErrorMessage } from '../utils/helpers';

interface MyScreenProps {
  navigation: any;
}

export const MyScreen: React.FC<MyScreenProps> = ({ navigation }) => {
  const { setLoadingState, setError, loadingState, error, clearError } = useAppContext();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoadingState(LOADING_STATES.LOADING);
      setError(null);

      const result = await apiService.getCurrentPrice();
      setData(result);
      setLoadingState(LOADING_STATES.SUCCESS);
    } catch (err) {
      const errorMsg = getErrorMessage(err);
      setError({ message: errorMsg, data: err });
      setLoadingState(LOADING_STATES.ERROR);
    }
  };

  return (
    <ScrollView style={styles.container}>
      {error && (
        <ErrorMessage message={error.message} onDismiss={clearError} onRetry={fetchData} />
      )}
      {data && !error && (
        <Card>
          <Text style={styles.title}>Data</Text>
          {/* Render data */}
        </Card>
      )}
      <LoadingOverlay visible={loadingState === LOADING_STATES.LOADING} />
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F8F9FA' },
  title: { fontSize: 18, fontWeight: '600', color: '#333' },
});
```

## Resources

- [React Native Docs](https://reactnative.dev)
- [React Navigation Docs](https://reactnavigation.org)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Axios Documentation](https://axios-http.com)

## Need Help?

1. Check error messages in Metro bundler terminal
2. Use React Native Debugger for inspection
3. Review project documentation (README.md, API_INTEGRATION.md)
4. Check similar screens for implementation patterns
5. Test API endpoints with curl before debugging code

---

Happy coding! 🚀
