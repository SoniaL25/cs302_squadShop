import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Package } from 'lucide-react';
import { useApp } from '../contexts/AppContext';

const LoginPage = () => {
  const navigate = useNavigate();
  const { user, handleGoogleLogin, handleAuthCallback } = useApp();

  // Redirect if already logged in
  useEffect(() => {
    if (user) {
      navigate('/explore');
    }
  }, [user, navigate]);

  // Check if redirected back from Google OAuth
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const token = urlParams.get('token') || urlParams.get('access_token');
    const email = urlParams.get('email');
    const name = urlParams.get('name');
    const picture = urlParams.get('picture');
    const google_id = urlParams.get('google_id');
    const error = urlParams.get('error');
    
    if (error) {
      console.error('❌ Authentication error:', error);
      alert('Authentication failed. Please try again.');
      navigate('/login', { replace: true });
    } else if (token && email) {
      console.log('✅ Authentication successful');
      
      handleAuthCallback({
        access_token: token,
        user: { email, name, picture, google_id: google_id || email }
      });
      
      navigate('/explore', { replace: true });
    }
  }, [handleAuthCallback, navigate]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 to-orange-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md p-8">
        <div className="flex items-center justify-center mb-8">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-amber-800 rounded flex items-center justify-center">
              <Package className="w-5 h-5 text-white" />
            </div>
            <span className="text-3xl font-bold text-amber-900">SquadShop</span>
          </div>
        </div>

        <h2 className="text-2xl font-bold text-center mb-2">Welcome to SquadShop</h2>
        <p className="text-gray-600 text-center mb-8">
          Join group buys and save money together
        </p>

        <button
          onClick={handleGoogleLogin}
          className="w-full bg-white border-2 border-gray-300 text-gray-700 py-3 px-4 rounded-lg font-semibold hover:bg-gray-50 transition flex items-center justify-center gap-3 mb-4"
        >
          <svg className="w-6 h-6" viewBox="0 0 24 24">
            <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
            <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
            <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
            <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
          </svg>
          Continue with Google
        </button>

        <div className="text-center text-sm text-gray-500">
          <p>By continuing, you agree to SquadShop's</p>
          <p className="mt-1">
            <a href="#" className="text-amber-800 hover:underline">Terms of Service</a>
            {' '}&{' '}
            <a href="#" className="text-amber-800 hover:underline">Privacy Policy</a>
          </p>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;