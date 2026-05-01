import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../contexts/AppContext';
import Header from '../components/Header';
import { LogOut } from 'lucide-react';
import { UserCircleIcon } from '@heroicons/react/24/solid'; 

const ProfilePage = () => {
  const navigate = useNavigate();
  const { user, logout } = useApp();
  const [activeTab, setActiveTab] = useState('account');

  const handleLogout = () => {
    if (window.confirm('Are you sure you want to logout?')) {
      logout();
      navigate('/login');
    }
  };

  return (
    <>
      <Header />
      <div className="max-w-4xl mx-auto px-6 py-8">
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-3xl font-bold">Profile Settings</h1>
          <button
            onClick={handleLogout}
            className="flex items-center gap-2 bg-red-600 text-white px-6 py-2 rounded-lg font-semibold hover:bg-red-700 transition"
          >
            <LogOut className="w-5 h-5" />
            Logout
          </button>
        </div>

        <div className="flex gap-8">
          <div className="w-64 space-y-2">
            {['account', 'orders', 'groups', 'favorites'].map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`w-full text-left px-4 py-3 rounded-lg font-semibold capitalize ${activeTab === tab ? 'bg-amber-800 text-white' : 'hover:bg-gray-100'
                  }`}
              >
                {tab === 'account' ? 'Account Details' : tab === 'orders' ? 'Order History' : tab === 'groups' ? 'My Groups' : 'Favorites'}
              </button>
            ))}
          </div>

          <div className="flex-1 bg-white rounded-xl p-6 shadow-sm">
            <h2 className="text-xl font-bold mb-6">
              {activeTab === 'account' ? 'Account Details' : activeTab === 'orders' ? 'Order History' : activeTab === 'groups' ? 'My Groups' : 'Favorites'}
            </h2>

            {activeTab === 'account' && (
              <div className="space-y-4">
                <div className="flex justify-center mb-6">
                  {user?.picture ? (
                    <img
                      src={user.picture}
                      alt="Profile"
                      className="w-24 h-24 rounded-full object-cover"
                    />
                  ) : (
                    <UserCircleIcon className="w-24 h-24 text-gray-400" />
                  )}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
                  <input
                    type="text"
                    value={user?.name}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    placeholder="Full Name"
                    readOnly
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                  <input
                    type="email"
                    value={user?.email}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    placeholder="Email"
                    readOnly
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Google ID</label>
                  <input
                    type="text"
                    value={user?.google_id || user?.id}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    placeholder="Google ID"
                    readOnly
                  />
                </div>
                <p className="text-sm text-gray-500 mt-4">
                  Account information is managed through Google and cannot be edited here.
                </p>
              </div>
            )}
          {activeTab === 'orders' && (
            <div>
              <p className="text-gray-600 mb-4">View your complete order history in the Orders tab.</p>
              <button
                onClick={() => navigate('/orders')}
                className="bg-amber-800 text-white px-6 py-2 rounded-lg font-semibold hover:bg-amber-900"
              >
                Go to Orders
              </button>
            </div>
          )}
          {activeTab === 'groups' && (
            <div>
              <p className="text-gray-600">You haven't joined any groups yet.</p>
            </div>
          )}
          {activeTab === 'favorites' && (
            <div>
              <p className="text-gray-600">You haven't added any favorites yet.</p>
            </div>
          )}
        </div>
      </div>
    </div >
    </>
  );
};

export default ProfilePage;