import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { Heart, User } from 'lucide-react';
import { useApp } from '../contexts/AppContext';

const Header = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useApp();
  const [showUserMenu, setShowUserMenu] = useState(false);

  const isActive = (path) => location.pathname === path;

  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-8">
          <div 
            className="flex items-center gap-2 cursor-pointer"
            onClick={() => navigate('/explore')}
          >
            <div className="flex items-center gap-1 text-amber-800">
              <div className="w-2 h-2 bg-amber-800 rounded-sm"></div>
              <div className="w-2 h-2 bg-amber-800 rounded-sm"></div>
              <div className="w-2 h-2 bg-amber-800 rounded-sm"></div>
            </div>
            <span className="text-2xl font-bold text-amber-900">SquadShop</span>
          </div>

          <nav className="flex gap-6">
            <button
              onClick={() => navigate('/explore')}
              className={`text-lg font-semibold ${
                isActive('/explore') || location.pathname.startsWith('/group/')
                  ? 'text-black'
                  : 'text-gray-500'
              }`}
            >
              Explore
            </button>
            <button
              onClick={() => navigate('/orders')}
              className={`text-lg font-semibold ${
                isActive('/orders') ? 'text-black' : 'text-gray-500'
              }`}
            >
              Orders
            </button>
          </nav>
        </div>

        <div className="flex items-center gap-4">
          <button className="p-2 hover:bg-gray-100 rounded-full transition">
            <Heart className="w-6 h-6 text-red-500 fill-red-500" />
          </button>
          <div className="relative">
            <button 
              onClick={() => setShowUserMenu(!showUserMenu)}
              className="p-2 hover:bg-gray-100 rounded-full transition"
            >

            <User className="w-6 h-6" />

            </button>
            {showUserMenu && (
              <div className="absolute right-0 mt-2 w-80 bg-white rounded-lg shadow-lg border border-gray-200 py-2 whitespace-nowrap overflow-hidden text-ellipsis">
                <div className="px-4 py-3 border-b border-gray-200">
                  <div className="flex items-center gap-3">
                    <div className="w-12 h-12 rounded-full bg-gray-200 flex items-center justify-center">
                      <User className="w-6 h-6 text-gray-500" />
                    </div>
                    <div>
                      <p className="font-semibold">{user?.name}</p>
                      <p className="text-sm text-gray-500">{user?.email}</p>
                    </div>
                  </div>
                </div>
                <button
                  onClick={() => {
                    navigate('/profile');
                    setShowUserMenu(false);
                  }}
                  className="w-full text-left px-4 py-2 hover:bg-gray-100"
                >
                  Profile
                </button>
                <button
                  onClick={() => {
                    logout();
                    navigate('/login');
                  }}
                  className="w-full text-left px-4 py-2 hover:bg-gray-100 text-red-600"
                >
                  Logout
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;