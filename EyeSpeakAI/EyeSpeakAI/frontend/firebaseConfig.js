/**
 * EyeSpeak AI - Firebase Web SDK Configuration & Initialization
 * 
 * Provides Firebase Authentication initialization for Email/Password, 
 * Email Verification, Phone Auth (reCAPTCHA + SMS OTP), Password Reset,
 * and Auth State Management.
 */

// Default / fallback Firebase Web configuration template
// Fill in your project credentials here or in the .env file (FIREBASE_API_KEY, etc.)
window.FIREBASE_CONFIG = window.FIREBASE_CONFIG || {
  apiKey: "AIzaSyDummyKeyReplaceWithYourFirebaseApiKey",
  authDomain: "eyespeak-ai-auth.firebaseapp.com",
  projectId: "eyespeak-ai-auth",
  storageBucket: "eyespeak-ai-auth.appspot.com",
  messagingSenderId: "123456789012",
  appId: "1:123456789012:web:abcdef1234567890"
};

/**
 * Initialize Firebase Application & Authentication Service.
 * Attempts to load dynamic configuration from backend /api/v1/auth/firebase-config if available.
 */
async function initEyeSpeakFirebase() {
  try {
    const res = await fetch("/api/v1/auth/firebase-config");
    if (res.ok) {
      const data = await res.json();
      if (data.is_configured && data.config && data.config.apiKey) {
        window.FIREBASE_CONFIG = data.config;
      }
    }
  } catch (err) {
    console.warn("[Firebase Config] Using static/local configuration template.", err);
  }

  if (!firebase.apps || !firebase.apps.length) {
    try {
      firebase.initializeApp(window.FIREBASE_CONFIG);
      console.log("[Firebase Auth] Initialized Firebase app:", window.FIREBASE_CONFIG.projectId);
    } catch (e) {
      console.error("[Firebase Auth] Initialization error:", e);
    }
  }

  return firebase.auth();
}

// Global accessor
window.initEyeSpeakFirebase = initEyeSpeakFirebase;
