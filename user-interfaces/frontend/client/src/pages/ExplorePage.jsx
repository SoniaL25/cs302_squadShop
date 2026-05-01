import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useLazyQuery } from '@apollo/client';
import { Search, ChevronRight, Heart, Users } from 'lucide-react';
import { LIST_PRODUCTS } from '../graphql/queries';
import { groupBuyService } from '../services/groupBuyService';
import { useApp } from '../contexts/AppContext';
import Header from '../components/Header';

const ExplorePage = () => {
  const navigate = useNavigate();
  const { setSelectedGroup } = useApp();
  const [featuredIndex, setFeaturedIndex] = useState(0);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [enrichedProducts, setEnrichedProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [listProducts] = useLazyQuery(LIST_PRODUCTS);

  // Fetch products from catalog and enrich with group buy data
  useEffect(() => {
    const fetchAndEnrichProducts = async () => {
      try {
        setLoading(true);
        setError(null);

        console.log('🔍 Fetching products from Catalog Service via GraphQL...');
        
        // Get all products from catalog
        const { data: catalogData } = await listProducts();
        
        if (!catalogData?.listGroups || catalogData.listGroups.length === 0) {
          console.log('⚠️ No products found in catalog');
          setEnrichedProducts([]);
          setLoading(false);
          return;
        }

        const products = catalogData.listGroups;
        console.log(`✅ Found ${products.length} products from catalog`);

        // For each product, check if there's a corresponding group buy
        console.log('🔍 Checking for corresponding group buys...');
        
        // Get all group buys first
        const allGroupBuys = await groupBuyService.getAllGroupBuys();
        console.log('✅ Fetched all group buys:', allGroupBuys);
        
        const enrichedData = await Promise.all(
          products.map(async (product) => {
            try {
              // Find OPEN groups for this product that aren't full
              const matchingGroups = allGroupBuys.filter(group => 
                String(group.product_id) === String(product.id) &&
                group.status === 'OPEN' &&
                group.current_participants < group.max_participants
              );
              
              const groupBuy = matchingGroups[0]; // Take the first available group
              
              if (groupBuy) {
                console.log(`✅ Found group buy for product ${product.id}:`, groupBuy);
                
                // Calculate days remaining
                const startTime = new Date(groupBuy.start_time);
                const expiryTime = new Date(groupBuy.expiry_time);
                const now = new Date();
                const daysRemaining = Math.ceil((expiryTime - now) / (1000 * 60 * 60 * 24));
                
                return {
                  // Product info
                  id: product.id,
                  product_id: product.id,
                  name: product.name,
                  description: product.description,
                  price: product.price,
                  stock: product.stock,
                  image: product.image,
                  
                  // Group buy info
                  hasGroup: true,
                  groupBuyId: groupBuy.id,
                  group_status: groupBuy.status,
                  current_participants: groupBuy.current_participants,
                  max_participants: groupBuy.max_participants,
                  shipping_fee: groupBuy.shipping_fee,
                  seller_email: groupBuy.seller_email,
                  start_time: groupBuy.start_time,
                  expiry_time: groupBuy.expiry_time,
                  daysRemaining: daysRemaining,
                  participantsProgress: (groupBuy.current_participants / groupBuy.max_participants) * 100,
                };
              } else {
                // Product exists but no group buy
                console.log(`ℹ️ No group buy for product ${product.id}`);
                return {
                  id: product.id,
                  product_id: product.id,
                  name: product.name,
                  description: product.description,
                  price: product.price,
                  stock: product.stock,
                  image: product.image,
                  hasGroup: false,
                };
              }
            } catch (err) {
              // Error fetching group buy
              console.error(`❌ Error checking group buy for product ${product.id}:`, err);
              return {
                id: product.id,
                product_id: product.id,
                name: product.name,
                description: product.description,
                price: product.price,
                stock: product.stock,
                image: product.image,
                hasGroup: false,
              };
            }
          })
        );

        console.log('✅ Products enriched with group data:', enrichedData);
        setEnrichedProducts(enrichedData);
      } catch (err) {
        console.error('❌ Error fetching products:', err);
        setError(err);
        setEnrichedProducts([]);
      } finally {
        setLoading(false);
      }
    };

    fetchAndEnrichProducts();
  }, [listProducts]);

  // Featured carousel - only show products with active groups
  const featuredProducts = enrichedProducts
    .filter(p => p.hasGroup && p.group_status === 'OPEN')
    .slice(0, 3);

  useEffect(() => {
    if (featuredProducts.length === 0) return;
    const timer = setInterval(() => {
      setFeaturedIndex((prev) => (prev + 1) % featuredProducts.length);
    }, 5000);
    return () => clearInterval(timer);
  }, [featuredProducts.length]);

  const getTimeRemainingText = (daysRemaining) => {
    if (daysRemaining > 1) return `${daysRemaining} days`;
    if (daysRemaining === 1) return '1 day';
    if (daysRemaining === 0) return 'Today';
    return 'Expired';
  };

  // Filter products
  const filteredProducts = enrichedProducts.filter(product => {
    const matchesSearch = product.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         product.product_id?.toLowerCase().includes(searchQuery.toLowerCase());
    
    let matchesStatus = true;
    if (statusFilter !== 'all') {
      if (statusFilter === 'open') {
        matchesStatus = product.hasGroup && product.group_status === 'OPEN';
      } else if (statusFilter === 'closed') {
        matchesStatus = product.hasGroup && product.group_status === 'FINALISED';
      } else if (statusFilter === 'completed') {
        matchesStatus = product.hasGroup && product.group_status === 'COMPLETED';
      } else if (statusFilter === 'no_group') {
        matchesStatus = !product.hasGroup;
      }
    }
    
    return matchesSearch && matchesStatus;
  });

  const handleProductClick = (product) => {
    // Always allow navigation - users can create groups for products without active groups
    setSelectedGroup(product);
    navigate(`/group/${product.product_id}`);
  };

  const handleRefresh = async () => {
    window.location.reload();
  };

  if (loading) {
    return (
      <>
        <Header />
        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="flex items-center justify-center h-96">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-amber-800 mx-auto mb-4"></div>
              <p className="text-gray-600">Loading products...</p>
            </div>
          </div>
        </div>
      </>
    );
  }

  if (error) {
    return (
      <>
        <Header />
        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <h3 className="text-red-800 font-semibold mb-2">Error loading products</h3>
            <p className="text-red-600 mb-4">{error.message}</p>
            <button
              onClick={handleRefresh}
              className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700"
            >
              Retry
            </button>
          </div>
        </div>
      </>
    );
  }

  return (
    <>
      <Header />
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Featured carousel - only products with active groups */}
        {featuredProducts.length > 0 && (
          <div className="relative mb-8 h-80 rounded-2xl overflow-hidden">
            {featuredProducts.map((product, idx) => (
              <div
                key={product.groupBuyId}
                className={`absolute inset-0 transition-opacity duration-500 ${
                  idx === featuredIndex ? 'opacity-100' : 'opacity-0'
                }`}
              >
                <img src={product.image} alt={product.name} className="w-full h-full object-cover" />
                <div className="absolute inset-0 bg-gradient-to-r from-red-900/70 to-transparent flex items-center">
                  <div className="ml-12 text-white max-w-md">
                    <div className="flex items-center gap-2 mb-2">
                      <Users className="w-5 h-5" />
                      <span className="text-sm font-semibold">Group Buy #{product.groupBuyId}</span>
                    </div>
                    <h2 className="text-3xl font-bold mb-4">{product.name}</h2>
                    <p className="text-lg mb-2">
                      Participants: {product.current_participants}/{product.max_participants}
                    </p>
                    <p className="text-lg mb-2">Available: {product.stock} units</p>
                    <p className="text-lg mb-6">Price: ${product.price}/item</p>
                    <button
                      onClick={() => handleProductClick(product)}
                      className="bg-yellow-400 text-black px-8 py-3 rounded-full font-semibold hover:bg-yellow-300 transition flex items-center gap-2"
                    >
                      Join Group Buy
                      <ChevronRight className="w-5 h-5" />
                    </button>
                  </div>
                </div>
                <div className="absolute top-4 right-4 flex gap-2">
                  <span className="bg-yellow-500 text-black px-4 py-1 rounded-full text-sm font-semibold">
                    {getTimeRemainingText(product.daysRemaining)} left
                  </span>
                  <span className="bg-green-600 text-white px-4 py-1 rounded-full text-sm font-semibold">
                    {product.group_status}
                  </span>
                </div>
              </div>
            ))}
            
            <div className="absolute bottom-8 left-1/2 transform -translate-x-1/2 flex gap-2">
              {featuredProducts.map((_, idx) => (
                <button
                  key={idx}
                  onClick={() => setFeaturedIndex(idx)}
                  className={`w-2 h-2 rounded-full transition ${
                    idx === featuredIndex ? 'bg-white w-8' : 'bg-white/50'
                  }`}
                />
              ))}
            </div>
          </div>
        )}

        {/* Search and filters */}
        <div className="flex gap-4 mb-6">
          <select 
            className="px-4 py-2 border border-gray-300 rounded-lg"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="all">All Products</option>
            <option value="open">With Open Groups</option>
            <option value="closed">With Closed Groups</option>
            <option value="completed">With Completed Groups</option>
            <option value="no_group">Without Groups</option>
          </select>

          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search products..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg"
            />
          </div>

          <button
            onClick={handleRefresh}
            className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 flex items-center gap-2"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            Refresh
          </button>
        </div>

        <h3 className="text-2xl font-bold mb-6">All Products ({filteredProducts.length})</h3>
        
        {/* Products grid */}
        {filteredProducts.length === 0 ? (
          <div className="text-center py-12">
            <Users className="w-16 h-16 mx-auto text-gray-400 mb-4" />
            <p className="text-gray-500 text-lg">No products found</p>
            <button
              onClick={handleRefresh}
              className="mt-4 bg-amber-800 text-white px-6 py-2 rounded-lg hover:bg-amber-900"
            >
              Reload Products
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {filteredProducts.map((product) => (
              <div
                key={product.id}
                className={`bg-white rounded-xl overflow-hidden shadow-md hover:shadow-xl transition cursor-pointer border-2 ${
                  product.hasGroup 
                    ? 'border-transparent hover:border-amber-800' 
                    : 'border-gray-200 hover:border-gray-400'
                }`}
                onClick={() => handleProductClick(product)}
              >
                <div className="relative h-48">
                  <img src={product.image} alt={product.name} className="w-full h-full object-cover" />
                  
                  {/* Badges */}
                  <div className="absolute top-2 left-2 flex flex-col gap-1">
                    {product.hasGroup && (
                      <>
                        <span className="bg-yellow-500 text-black px-3 py-1 rounded-full text-xs font-semibold">
                          {getTimeRemainingText(product.daysRemaining)} left
                        </span>
                        <span className={`px-3 py-1 rounded-full text-xs font-semibold ${
                          product.group_status === 'OPEN' ? 'bg-green-600 text-white' : 
                          product.group_status === 'FINALISED' ? 'bg-orange-600 text-white' :
                          'bg-gray-600 text-white'
                        }`}>
                          {product.group_status}
                        </span>
                      </>
                    )}
                    {!product.hasGroup && (
                      <span className="bg-gray-500 text-white px-3 py-1 rounded-full text-xs font-semibold">
                        No Group
                      </span>
                    )}
                  </div>

                  <button 
                    className="absolute top-2 right-2 p-2 bg-white rounded-full hover:bg-gray-100"
                    onClick={(e) => e.stopPropagation()}
                  >
                    <Heart className="w-5 h-5" />
                  </button>
                </div>

                <div className="p-4">
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="font-bold text-lg">{product.name}</h4>
                    {product.hasGroup && (
                      <span className="text-xs text-gray-500">GB #{product.groupBuyId}</span>
                    )}
                  </div>

                  <p className="text-sm text-gray-600 mb-1 line-clamp-2">{product.description}</p>
                  <p className="text-sm font-semibold text-amber-900 mb-3">Price: ${product.price}/item</p>
                  
                  {/* Group Progress Bar - Only if group exists */}
                  {product.hasGroup && (
                    <div className="mb-3">
                      <div className="flex justify-between text-xs text-gray-600 mb-1">
                        <span className="flex items-center gap-1">
                          <Users className="w-3 h-3" />
                          Participants: {product.current_participants}/{product.max_participants}
                        </span>
                        <span>{Math.round(product.participantsProgress)}%</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-blue-500 h-2 rounded-full transition-all"
                          style={{ width: `${product.participantsProgress}%` }}
                        />
                      </div>
                    </div>
                  )}

                  {/* Bottom Info */}
                  <div className="flex items-center justify-between text-xs text-gray-500 mt-3">
                    <span>Stock: {product.stock}</span>
                    {product.hasGroup && product.shipping_fee && (
                      <span>Shipping: ${product.shipping_fee}</span>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </>
  );
};

export default ExplorePage;