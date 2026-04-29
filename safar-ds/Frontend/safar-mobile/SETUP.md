# Setup Guide - Safar AI Mobile App

This guide will help you set up and run the React Native Safar AI application.

## Quick Start (5 minutes)

### 1. Prerequisites Check
Verify you have:
- Node.js v16+ (`node --version`)
- npm or yarn (`npm --version`)
- Android Studio OR Xcode installed

### 2. Install Dependencies
```bash
cd safar-mobile
npm install
```

### 3. Configure Backend URL
Edit `.env`:
```env
API_BASE_URL=http://localhost:5000
API_TIMEOUT=10000
ENABLE_LOGGING=true
```

**For Android Emulator**, use: `http://10.0.2.2:5000`  
**For iOS Simulator**, use: `http://localhost:5000`

### 4. Start Development Server
```bash
npm start
```

### 5. Run App (in another terminal)

**Android:**
```bash
npm run android
```

**iOS:**
```bash
npm run ios
```

---

## Detailed Setup

### System Requirements

| Requirement | Android | iOS |
|------------|---------|-----|
| OS | Windows/Mac/Linux | Mac only |
| RAM | 8GB minimum | 8GB minimum |
| Disk Space | 10GB | 15GB |
| JDK | 11+ | - |
| Xcode | - | 13+ |

### Step-by-Step Android Setup

1. **Install Android Studio**
   - Download from https://developer.android.com/studio
   - Install and complete setup wizard
   - Install Android SDK API 30+

2. **Create/Start Emulator**
   ```bash
   # List available AVDs
   emulator -list-avds
   
   # Start an emulator
   emulator -avd YourAVDName
   ```

3. **Install App**
   ```bash
   npm run android
   ```

### Step-by-Step iOS Setup

1. **Install Dependencies**
   ```bash
   cd ios
   pod install
   cd ..
   ```

2. **Run App**
   ```bash
   npm run ios
   ```

---

## Environment Configuration

### .env File Options

```env
# API Configuration
API_BASE_URL=http://localhost:5000
API_TIMEOUT=10000

# Features
ENABLE_LOGGING=true
```

### Backend URL for Different Scenarios

| Scenario | URL |
|----------|-----|
| Local Development (Android Emulator) | `http://10.0.2.2:5000` |
| Local Development (iOS Simulator) | `http://localhost:5000` |
| Physical Device (same network) | `http://192.168.x.x:5000` |
| Production | `https://api.example.com` |

---

## Running the App

### Terminal 1: Start Metro Bundler
```bash
npm start
```

### Terminal 2: Build and Run
```bash
# Android
npm run android

# iOS
npm run ios
```

### Alternative: Run with Emulator
```bash
# Android (must have emulator running)
react-native run-android

# iOS
react-native run-ios --simulator="iPhone 14"
```

---

## Troubleshooting

### Installation Issues

**Issue:** `npm install` fails
```bash
# Solution: Clear cache and reinstall
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

**Issue:** Pod install fails (iOS)
```bash
# Solution
cd ios
rm -rf Pods Podfile.lock
pod install
cd ..
```

### Runtime Issues

**Issue:** "Cannot find variable: process"
```bash
# Solution: Make sure .env is in root and restart Metro
npm start -- --reset-cache
```

**Issue:** "Metro has encountered an error"
```bash
# Solution: Hard reset
npm run reset
```

**Issue:** App won't connect to API
1. Check Flask backend is running: `curl http://localhost:5000/health`
2. Verify API_BASE_URL in `.env`
3. For emulator: use `10.0.2.2` instead of `localhost`

### Device Issues

**Android:** Device not showing in `adb devices`
```bash
# Kill and restart adb server
adb kill-server
adb start-server
```

**iOS:** Trust certificate on device
- Settings → Developer Settings → Trust certificate

---

## Development Workflow

### 1. Make Changes to Code
Edit any file in `src/`

### 2. Save and Hot Reload
- Changes auto-reload in the app
- If not, press `R` in Metro terminal

### 3. Test on Device
- Android: Test on emulator or physical device
- iOS: Test on simulator or device

### 4. Check Errors
- Look for errors in Metro terminal
- Use React Native Debugger for deep debugging
- Check device logs:
  ```bash
  # Android
  adb logcat | grep React
  
  # iOS
  xcrun simctl spawn booted log stream --predicate 'eventMessage contains "React"'
  ```

---

## Project Structure Explained

```
safar-mobile/
├── src/
│   ├── screens/        # App pages/screens
│   ├── services/       # API communication
│   ├── components/     # Reusable UI components
│   ├── context/        # Global state
│   ├── navigation/     # Navigation setup
│   └── utils/          # Helper functions
├── App.tsx             # Main app file
├── .env                # Configuration
└── package.json        # Dependencies
```

---

## Testing the Features

### 1. Home Screen
- View current price data
- See navigation to all features
- Pull to refresh

### 2. Price Prediction
- Enter a price (e.g., 100.50)
- Tap "Predict Price"
- See prediction results

### 3. User Classification
- Enter spending and age
- Get user category and recommendations

### 4. Budget Forecast
- Enter budget and months
- Get forecast with monthly breakdown

### 5. Personalized Tips
- Get AI-powered financial advice
- See numbered tips with details

---

## API Integration

All API calls go through `src/services/api.ts`. Endpoints:

```
GET  /api/price/current           - Current price
GET  /api/price/predict           - Price prediction
POST /api/user/classify           - User classification
POST /api/user/budget-forecast    - Budget forecast
POST /api/tips/personalized       - Personalized tips
GET  /health                      - API health check
```

---

## Next Steps

1. **Familiarize yourself** with the project structure
2. **Test all features** by running through each screen
3. **Modify API endpoints** if your backend differs
4. **Customize UI** to match your branding
5. **Add authentication** if needed
6. **Test on real devices** before deployment

---

## Common Commands

```bash
# Start dev server
npm start

# Run on Android
npm run android

# Run on iOS
npm run ios

# Reset everything
npm run reset

# Run tests
npm test

# Check TypeScript
npx tsc --noEmit

# Clean build
npm run android -- --mode release
```

---

## Getting Help

1. Check README.md for detailed documentation
2. Review error messages in Metro terminal
3. Use React Native Debugger for deep inspection
4. Check Flask backend logs for API errors

---

**You're all set! Start developing! 🚀**
