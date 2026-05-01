import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useQuery } from '@apollo/client';
import { ChevronLeft, Package, Clock, Users, ShoppingCart, ExternalLink, Info } from 'lucide-react';
import { GET_GROUP } from '../graphql/queries';
import { groupBuyService } from '../services/groupBuyService';
import { useApp } from '../contexts/AppContext';
import Header from '../components/Header';

const GroupDetailPage = () => {
  const navigate = useNavigate();
  const { id } = useParams(); // This is product_id
  const { user } = useApp();
  const [quantity, setQuantity] = useState(1);
  const [maxParticipants, setMaxParticipants] = useState(5);
  const [groupBuy, setGroupBuy] = useState(null);
  const [loadingGroupBuy, setLoadingGroupBuy] = useState(true);

  // Fetch product details from Catalog
  const { loading: loadingProduct, error: productError, data: productData } = useQuery(GET_GROUP, {
    variables: { id },
  });

  const product = productData?.getGroup;

  // Fetch existing group buy for this product
  useEffect(() => {
    const fetchGroupBuy = async () => {
      if (!id) return;

      try {
        setLoadingGroupBuy(true);
        
        console.log('🔍 Checking for group buy with product_id:', id);
        
        // Try to get group buy by product_id
        // Since we don't have a direct endpoint, we'll get all and filter
        const allGroups = await groupBuyService.getAllGroupBuys();
        
        // Find the first OPEN group for this product that's not full
        const openGroup = allGroups.find(group => 
          String(group.product_id) === String(id) &&
          group.status === 'OPEN' &&
          group.current_participants < group.max_participants
        );
        
        if (openGroup) {
          console.log('✅ Found open group:', openGroup);
          setGroupBuy(openGroup);
        } else {
          console.log('ℹ️ No open group found for product:', id);
          setGroupBuy(null);
        }
        
      } catch (err) {
        console.error('❌ Error fetching group buy:', err);
        setGroupBuy(null);
      } finally {
        setLoadingGroupBuy(false);
      }
    };

    fetchGroupBuy();
  }, [id]);

  if (loadingProduct || loadingGroupBuy) {
    return (
      <>
        <Header />
        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="flex items-center justify-center h-96">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-amber-800 mx-auto mb-4"></div>
              <p className="text-gray-600">Loading...</p>
            </div>
          </div>
        </div>
      </>
    );
  }

  if (productError || !product) {
    return (
      <>
        <Header />
        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <h3 className="text-red-800 font-semibold mb-2">Product not found</h3>
            <p className="text-red-600 mb-4">{productError?.message || 'Unable to load product details'}</p>
            <button
              onClick={() => navigate('/explore')}
              className="bg-amber-800 text-white px-4 py-2 rounded-lg hover:bg-amber-900"
            >
              Back to Explore
            </button>
          </div>
        </div>
      </>
    );
  }

  const getTimeRemaining = (closingDate) => {
    const now = new Date();
    const closing = new Date(closingDate);
    const diff = closing - now;
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    return days > 0 ? `Closes in ${days} days` : 'Closing soon';
  };

  const getDaysRemaining = (expiryTime) => {
    const now = new Date();
    const expiry = new Date(expiryTime);
    const diff = expiry - now;
    const days = Math.ceil(diff / (1000 * 60 * 60 * 24));
    return days;
  };

  const remainingStock = product.stock;
  const subtotal = product.price * quantity;

  // Determine if there's an active group
  const hasActiveGroup = !!groupBuy;
  
  // Calculate shipping fee and deposit
  const shippingFee = hasActiveGroup ? groupBuy.shipping_fee : 20.00;
  const maxParticipantsValue = hasActiveGroup ? groupBuy.max_participants : maxParticipants;
  const depositAmount = shippingFee / maxParticipantsValue;

  const handleCreateGroupBuy = () => {
    if (!user || !user.id) {
      alert('Please log in to create a group buy');
      navigate('/login');
      return;
    }

    // Navigate to delivery address page with create data
    navigate('/delivery-address', {
      state: {
        product_id: id,
        product_name: product.name,
        product_quantity: quantity,
        max_participants: maxParticipants,
        isJoining: false,
      }
    });
  };

  const handleJoinGroupBuy = () => {
    if (!user || !user.id) {
      alert('Please log in to join a group buy');
      console.log("👤 GroupDetailPage user:", user);
      navigate('/login');
      return;
    }

    if (!groupBuy) {
      alert('No active group found');
      return;
    }

    // Navigate to delivery address page with join data
    navigate('/delivery-address', {
      state: {
        product_id: id,
        product_name: product.name,
        product_quantity: quantity,
        group_id: groupBuy.id,
        isJoining: true,
      }
    });
  };

  const handleActionClick = () => {
    if (hasActiveGroup) {
      handleJoinGroupBuy();
    } else {
      handleCreateGroupBuy();
    }
  };

  return (
    <>
      <Header />
      <div className="max-w-7xl mx-auto px-6 py-8">
        <button
          onClick={() => navigate('/explore')}
          className="flex items-center gap-2 text-gray-600 hover:text-black mb-6"
        >
          <ChevronLeft className="w-5 h-5" />
          Back To Explore
        </button>

        <div className="grid grid-cols-2 gap-12">
          {/* Product Image */}
          <div>
            <div className="bg-gray-100 rounded-2xl overflow-hidden h-96 flex items-center justify-center">
              <img
                src={product.image}
                alt={product.name}
                className="max-w-full max-h-full object-contain"
              />
            </div>
          </div>

          {/* Product Details */}
          <div>
            <div className="mb-6">
              <h1 className="text-3xl font-bold mb-2">{product.name}</h1>
              <p className="text-sm text-gray-500">Product ID: {id}</p>
            </div>

            {/* Status Badges */}
            <div className="flex items-center gap-2 mb-6">
              <div className="flex items-center gap-1 px-3 py-1 rounded-full bg-yellow-100 text-yellow-700">
                <span className="text-sm font-semibold">Stock: {remainingStock} available</span>
              </div>
              {hasActiveGroup && (
                <>
                  <div className={`px-3 py-1 rounded-full text-sm font-semibold ${
                    groupBuy.status === 'OPEN' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'
                  }`}>
                    {groupBuy.status}
                  </div>
                  <div className="flex items-center gap-1 px-3 py-1 rounded-full bg-orange-100 text-orange-700">
                    <Clock className="w-4 h-4" />
                    <span className="text-sm font-semibold">
                      {getDaysRemaining(groupBuy.expiry_time)} days left
                    </span>
                  </div>
                </>
              )}
              {!hasActiveGroup && (
                <div className="px-3 py-1 rounded-full text-sm font-semibold bg-blue-100 text-blue-700">
                  No Active Group
                </div>
              )}
            </div>

            {/* Description */}
            <div className="mb-6">
              <h3 className="font-bold text-lg mb-2">Description</h3>
              <p className="text-gray-700">{product.description}</p>
            </div>

            {/* Group Buy Section */}
            <div className="bg-gray-50 rounded-xl p-6 mb-4">
              <h4 className="font-bold text-lg mb-4 flex items-center gap-2">
                <ShoppingCart className="w-5 h-5" />
                {hasActiveGroup ? `Join Group Buy #${groupBuy.id}` : 'Create New Group Buy'}
              </h4>

              {/* Product Name and Quantity/Price */}
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h4 className="font-bold text-xl">{product.name}</h4>
                  <p className="text-gray-600">Stock available: {remainingStock}</p>
                </div>
                <div className="text-right">
                  <div className="text-sm text-gray-600">Quantity</div>
                  <div className="flex items-center gap-2 mt-1">
                    <button
                      onClick={() => setQuantity(Math.max(1, quantity - 1))}
                      className="w-8 h-8 border border-gray-300 rounded hover:bg-gray-100 flex items-center justify-center"
                    >
                      -
                    </button>
                    <span className="w-8 text-center font-semibold">{quantity}</span>
                    <button
                      onClick={() => setQuantity(Math.min(remainingStock, quantity + 1))}
                      className="w-8 h-8 border border-gray-300 rounded hover:bg-gray-100 flex items-center justify-center"
                    >
                      +
                    </button>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-sm text-gray-600">Price</div>
                  <div className="text-2xl font-bold">${product.price}</div>
                </div>
              </div>

              {/* Max Participants */}
              {hasActiveGroup ? (
                // Show current participants for existing group
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Group Participants
                  </label>
                  <div className="flex items-center gap-2 mb-2">
                    <Users className="w-5 h-5 text-gray-500" />
                    <span className="text-lg font-semibold">
                      {groupBuy.current_participants}/{groupBuy.max_participants} people
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-blue-500 h-2 rounded-full transition-all"
                      style={{
                        width: `${(groupBuy.current_participants / groupBuy.max_participants) * 100}%`
                      }}
                    />
                  </div>
                </div>
              ) : (
                // Show max participants input for creating new group
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Set Max Participants for New Group
                  </label>
                  <div className="flex items-center gap-2">
                    <Users className="w-5 h-5 text-gray-500" />
                    <input
                      type="number"
                      min="2"
                      max="20"
                      value={maxParticipants}
                      onChange={(e) => setMaxParticipants(Math.max(2, Math.min(20, parseInt(e.target.value) || 2)))}
                      className="w-20 px-3 py-2 border border-gray-300 rounded-lg"
                    />
                    <span className="text-sm text-gray-600">people</span>
                  </div>
                </div>
              )}

              {/* Shipping Fee Display */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-700">Shipping Fee:</span>
                  <span className="text-lg font-bold text-blue-800">
                    ${shippingFee.toFixed(2)}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-700">
                    Deposit Required (your share):
                  </span>
                  <span className="text-lg font-bold text-amber-800">
                    ${depositAmount.toFixed(2)}
                  </span>
                </div>
              </div>

              {/* Payment Information */}
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-4">
                <div className="flex items-start gap-3">
                  <Info className="w-5 h-5 text-yellow-600 mt-0.5 flex-shrink-0" />
                  <div className="text-sm text-yellow-800">
                    <p className="font-semibold mb-2">Payment Process:</p>
                    <ul className="space-y-1 list-disc list-inside">
                      <li><strong>Now:</strong> Pay deposit (${depositAmount.toFixed(2)}) to {hasActiveGroup ? 'join' : 'create'} the group</li>
                      <li><strong>After group is full:</strong> Pay remaining balance (${product.price})</li>
                      <li><strong>Refund policy:</strong> Full deposit refunded if you leave before group finalizes</li>
                    </ul>
                  </div>
                </div>
              </div>

              {/* Subtotal */}
              <div className="flex justify-between items-center mb-4 pb-4 border-b border-gray-300">
                <span className="text-lg font-semibold text-gray-700">Product Subtotal:</span>
                <span className="text-2xl font-bold text-amber-900">${subtotal.toFixed(2)}</span>
              </div>

              {/* Action Button */}
              <button
                onClick={handleActionClick}
                disabled={quantity > remainingStock || !user}
                className={`w-full text-white py-3 rounded-lg font-semibold transition disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center justify-center gap-2 ${
                  hasActiveGroup ? 'bg-blue-600 hover:bg-blue-700' : 'bg-amber-800 hover:bg-amber-900'
                }`}
              >
                {!user ? (
                  hasActiveGroup ? 'Login to Join Group Buy' : 'Login to Create Group Buy'
                ) : quantity > remainingStock ? (
                  'Not Enough Stock'
                ) : (
                  <>
                    {hasActiveGroup ? 'Join This Group Buy' : 'Create New Group Buy'}
                    <ExternalLink className="w-4 h-4" />
                  </>
                )}
              </button>
            </div>

            {/* No Group Message */}
            {!hasActiveGroup && (
              <div className="bg-gray-100 rounded-xl p-6 text-center">
                <Users className="w-12 h-12 mx-auto text-gray-400 mb-3" />
                <p className="text-gray-600 font-semibold">Be the first to create a group buy!</p>
                <p className="text-sm text-gray-500 mt-2">Set your preferred number of participants and start a new group</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
};

export default GroupDetailPage;