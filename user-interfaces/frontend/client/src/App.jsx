import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AppProvider, useApp } from './contexts/AppContext';
import LoginPage from './pages/LoginPage';
import ExplorePage from './pages/ExplorePage';
import GroupDetailPage from './pages/GroupDetailPage';
import OrdersPage from './pages/OrdersPage';
import CheckoutPage from './pages/CheckoutPage';
import ConfirmDeliveryPage from './pages/ConfirmDeliveryPage';
import ProfilePage from './pages/ProfilePage';
import PaymentReturnPage from './pages/PaymentReturnPage';
import DeliveryAddressPage from './pages/DeliveryAddressPage';

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { user } = useApp();
  
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  
  return children;
};

// Public Route Component (redirect to explore if already logged in)
const PublicRoute = ({ children }) => {
  const { user } = useApp();
  
  if (user) {
    return <Navigate to="/explore" replace />;
  }
  
  return children;
};

function AppRoutes() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public Routes */}
        <Route 
          path="/login" 
          element={
            <PublicRoute>
              <LoginPage />
            </PublicRoute>
          } 
        />
        <Route 
          path="/auth/callback" 
          element={
            <PublicRoute>
              <LoginPage />
            </PublicRoute>
          } 
        />

        {/* Protected Routes */}
        <Route 
          path="/explore" 
          element={
            <ProtectedRoute>
              <ExplorePage />
            </ProtectedRoute>
          } 
        />
        <Route 
          path="/group/:id" 
          element={
            <ProtectedRoute>
              <GroupDetailPage />
            </ProtectedRoute>
          } 
        />
        <Route 
          path="/orders" 
          element={
            <ProtectedRoute>
              <OrdersPage />
            </ProtectedRoute>
          } 
        />
        <Route 
          path="/checkout" 
          element={
            <ProtectedRoute>
              <CheckoutPage />
            </ProtectedRoute>
          } 
        />
        <Route 
          path="/confirm-delivery" 
          element={
            <ProtectedRoute>
              <ConfirmDeliveryPage />
            </ProtectedRoute>
          } 
        />
        <Route 
          path="/profile" 
          element={
            <ProtectedRoute>
              <ProfilePage />
            </ProtectedRoute>
          } 
        />
        <Route 
          path="/payment/success" 
          element={
            <ProtectedRoute>
              <PaymentReturnPage />
            </ProtectedRoute>
          } 
        />
        <Route 
          path="/delivery-address" 
          element={
            <ProtectedRoute>
              <DeliveryAddressPage />
            </ProtectedRoute>
          } 
        />

        {/* Redirect root to login or explore based on auth status */}
        <Route path="/" element={<Navigate to="/login" replace />} />
        
        {/* 404 - Redirect to explore or login */}
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

function App() {
  return (
    <AppProvider>
      <AppRoutes />
    </AppProvider>
  );
}

export default App;