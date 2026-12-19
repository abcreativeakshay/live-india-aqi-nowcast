// Firebase web config for project live-india-aqi-nowcast.
// These values are public identifiers, not secrets; access is
// controlled by Firestore security rules (backend/firestore.rules):
// public read for the dashboard, no client writes.
window.APP_CONFIG = {
  firebase: {
    apiKey: "AIzaSyDEK9-6Ab9wBBZmN40U7qkH9Mnt6ALXtwQ",
    authDomain: "live-india-aqi-nowcast.firebaseapp.com",
    projectId: "live-india-aqi-nowcast",
    storageBucket: "live-india-aqi-nowcast.firebasestorage.app",
    messagingSenderId: "1098518433573",
    appId: "1:1098518433573:web:c03dd1cdd5a8a7d2f114cc"
  },
  // Cloud Functions base URL (only if the project moves to Blaze;
  // hourly ingest currently runs via GitHub Actions -> Firestore).
  functionsBaseUrl: ""
};
