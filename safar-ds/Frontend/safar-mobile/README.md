# Safar AI Mobile App

React Native mobile application for Safar AI API integration, providing price prediction, user classification, budget forecasting, and personalized tips.

## Overview

This React Native application seamlessly integrates with the Safar AI Flask backend to deliver predictive analytics and financial insights directly on your mobile device. The app is built with TypeScript, uses Axios for API communication, and implements modern React patterns for state management and navigation.

## Features

✅ **Price Prediction** - Predict future price trends based on current prices  
✅ **User Classification** - Classify users based on spending patterns and demographics  
✅ **Budget Forecasting** - Generate financial forecasts for budget planning  
✅ **Personalized Tips** - Receive AI-powered financial advice tailored to your profile  
✅ **Real-time API Integration** - Seamless communication with Flask backend  
✅ **Error Handling** - Comprehensive error handling with user-friendly messages  
✅ **Loading States** - Clear loading indicators during API calls  
✅ **Responsive Design** - Flexbox-based layouts work across all screen sizes  

## Tech Stack

- **React Native 0.74.0** - Cross-platform mobile framework
- **TypeScript** - Type-safe JavaScript
- **React Navigation 6** - App navigation (Stack & Tab navigators)
- **Axios** - HTTP client for API requests
- **Context API** - State management
- **React Native Safe Area Context** - Safe area handling

## Project Structure

```
safar-mobile/
├── src/
│   ├── screens/              # Screen components
│   │   ├── HomeScreen.tsx
│   │   ├── PricePredictionScreen.tsx
│   │   ├── UserClassificationScreen.tsx
│   │   ├── BudgetForecastScreen.tsx
│   │   └── TipsScreen.tsx
│   ├── navigation/           # Navigation configuration
│   │   └── RootNavigator.tsx
│   ├── services/             # API services
│   │   └── api.ts
│   ├── components/           # Reusable components
│   │   └── CommonComponents.tsx
│   ├── context/              # Context providers
│   │   └── AppContext.tsx
│   ├── utils/                # Utility functions
│   │   ├── constants.ts
│   │   └── helpers.ts
│   └── styles/               # Shared styles (future use)
├── App.tsx                   # Main app component
├── index.js                  # Entry point
├── package.json              # Dependencies
├── tsconfig.json             # TypeScript config
├── babel.config.js           # Babel configuration
├── app.json                  # React Native app config
└── .env                      # Environment variables
```

## Prerequisites

Before getting started, ensure you have the following installed:

- **Node.js** (v16 or higher)
- **npm** or **yarn**
- **React Native CLI**: `npm install -g react-native-cli`
- **Android Studio** (for Android development) or **Xcode** (for iOS)
- **Java Development Kit (JDK)** 11 or higher (for Android)

## Installation

### 1. Navigate to the project directory

```bash
cd safar-mobile
```

### 2. Install dependencies

```bash
npm install
```

Or if you prefer yarn:

```bash
yarn install
```

### 3. Install Pods (iOS only)

```bash
cd ios
pod install
cd ..
```

### 4. Configure Environment Variables

Edit the `.env` file in the project root:

```env
API_BASE_URL=http://localhost:5000
API_TIMEOUT=10000
ENABLE_LOGGING=true
```

Update `API_BASE_URL` to match your Flask backend's actual address:
- **Local Android Emulator**: `http://10.0.2.2:5000`
- **Local iOS Simulator**: `http://localhost:5000`
- **Physical Device**: `http://<YOUR_MACHINE_IP>:5000`
- **Production**: `https://your-api-domain.com`

## Development Setup

### Android Development

#### Prerequisites
- Android SDK API level 24 or higher
- Android emulator or connected Android device

#### Starting Android Emulator

```bash
emulator -avd <AVD_NAME>
```

#### Run on Android

```bash
npm run android
# or
react-native run-android
```

### iOS Development

#### Prerequisites
- Xcode 13 or higher
- iOS 12.4 or higher

#### Run on iOS Simulator

```bash
npm run ios
# or
react-native run-ios
```

#### Run on Physical Device

1. Open `ios/SafarMobile.xcworkspace` in Xcode
2. Select your physical device from the device list
3. Press Run or use: `react-native run-ios --device`

## Running the App

### Development Mode

Start the Metro bundler:

```bash
npm start
# or
react-native start
```

Then in another terminal:

```bash
# For Android
npm run android

# For iOS
npm run ios
```

### Reset Cache

If you encounter issues, reset the Metro cache:

```bash
npm run reset
```

## API Endpoints Used

The app integrates with the following Flask API endpoints:

| Endpoint | Method | Description | Params |
|----------|--------|-------------|--------|
| `/api/price/current` | GET | Get current price | - |
| `/api/price/predict` | GET | Predict future prices | `current_price` |
| `/api/user/classify` | POST | Classify users | `spending`, `age` |
| `/api/user/budget-forecast` | POST | Forecast budget | `current_budget`, `months` |
| `/api/tips/personalized` | POST | Get personalized tips | `profile` |
| `/health` | GET | Health check | - |

## Usage

### Home Screen
- View current price data
- Access all main features via navigation cards
- Refresh data using pull-to-refresh

### Price Prediction
1. Enter the current price
2. Tap "Predict Price"
3. View predicted price, expected change, and confidence level

### User Classification
1. Enter annual spending and age
2. Tap "Classify User"
3. View classification results, category, and recommendations

### Budget Forecast
1. Enter current monthly budget and forecast period
2. Tap "Generate Forecast"
3. View projected budget, savings, and monthly breakdown

### Personalized Tips
1. Optionally describe your profile
2. Tap "Get Personalized Tips"
3. Review numbered tips with descriptions and impact scores

## Error Handling

The app includes comprehensive error handling:

- **Network Errors**: Detects connection issues and displays appropriate messages
- **API Errors**: Shows server error messages when available
- **Input Validation**: Validates user inputs before making API calls
- **Retry Mechanism**: Error messages include a "Retry" button for failed requests
- **Loading States**: Clear indicators during API operations

## State Management

The app uses React Context API for global state management:

- **AppContext**: Manages loading state, errors, connection status, and user data
- **useAppContext Hook**: Access app state from any component

```typescript
const { loadingState, error, clearError } = useAppContext();
```

## Debugging

### React Native Debugger

Install and use React Native Debugger:

```bash
# Global installation
npm install -g react-native-debugger

# Run the app in debug mode
npm start
```

### Console Logging

Check console output in the Metro bundler terminal or use device logs:

```bash
# For Android
adb logcat | grep ReactNativeJS

# For iOS
xcrun simctl spawn booted log stream --predicate 'eventMessage contains[c] "React"'
```

### Common Issues

**API Connection Failed**
- Verify Flask backend is running
- Check API_BASE_URL in `.env`
- For emulator, use `http://10.0.2.2:5000` for Android

**Module Not Found**
- Run `npm install` again
- Delete `node_modules` and reinstall
- Clear Metro cache: `npm run reset`

**Type Errors**
- Ensure TypeScript version matches `tsconfig.json`
- Rebuild: `npm run reset`

## Building for Release

### Android Release Build

```bash
cd android
./gradlew assembleRelease
cd ..
# APK will be at: android/app/build/outputs/apk/release/
```

### iOS Release Build

```bash
xcode-select --install  # If needed
cd ios
pod install
cd ..
open ios/SafarMobile.xcworkspace
# In Xcode: Product → Build For → Running
```

## Deployment

### Google Play Store
1. Build release APK: `./gradlew assembleRelease`
2. Sign the APK with your keystore
3. Upload to Google Play Console

### Apple App Store
1. Build release in Xcode
2. Create App Store Connect record
3. Upload through Xcode or Transporter

For detailed deployment instructions, see [React Native Deployment Guide](https://reactnative.dev/docs/signed-apk-android).

## Testing

Run tests:

```bash
npm test
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly on Android and iOS
4. Submit a pull request

## Troubleshooting Guide

| Issue | Solution |
|-------|----------|
| App won't start | Run `npm install && npm start -- --reset-cache` |
| API calls failing | Check API_BASE_URL and Flask backend status |
| Android emulator not found | Use `emulator -list-avds` and start one |
| Metro bundler errors | Delete `node_modules` and reinstall |
| Pod install fails | Run `cd ios && rm -rf Pods && pod install && cd ..` |

## Performance Optimization Tips

- Use React.memo() for expensive components
- Implement flatlist with keyExtractor for lists
- Optimize re-renders with useMemo and useCallback
- Lazy load screens when possible
- Monitor network requests using Network tab in debugger

## Security Considerations

- Never commit `.env` files with real credentials
- Validate all user inputs before sending to API
- Use HTTPS in production
- Implement secure token storage for authentication
- Add certificate pinning for API requests in production

## License

This project is part of the Safar AI ecosystem.

## Support & Feedback

For issues, questions, or feature requests, contact the development team.

## Changelog

### Version 1.0.0 (Initial Release)
- Core features implemented
- All API endpoints integrated
- Error handling and loading states
- Responsive UI design
- Android and iOS support

---

**Happy coding! 🚀**
