import axios from 'axios';

// Use localhost for browser requests
const DELIVERY_API_URL = process.env.REACT_APP_DELIVERY_API_URL || 'http://user-service-alb-1831695557.ap-southeast-1.elb.amazonaws.com/delivery';

console.log('🔧 Delivery API URL:', DELIVERY_API_URL);

// Create axios instance with default config
const deliveryApi = axios.create({
  baseURL: DELIVERY_API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// Add request interceptor
deliveryApi.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    console.log('🔵 Delivery API Request:', {
      method: config.method?.toUpperCase(),
      url: config.url,
      baseURL: config.baseURL,
      fullURL: `${config.baseURL}${config.url}`,
      data: config.data,
    });
    return config;
  },
  (error) => {
    console.error('🔴 Request Interceptor Error:', error);
    return Promise.reject(error);
  }
);

// Add response interceptor
deliveryApi.interceptors.response.use(
  (response) => {
    console.log('✅ Delivery API Response:', {
      status: response.status,
      url: response.config.url,
      data: response.data,
    });
    return response;
  },
  (error) => {
    console.error('❌ Delivery API Error:', {
      url: error.config?.url,
      message: error.message,
      response: error.response?.data,
      status: error.response?.status,
      code: error.code,
    });
    return Promise.reject(error);
  }
);

// Delivery API Methods
export const deliveryService = {
  /**
   * Get buyer's delivery status for a group buy
   * @param {number} groupbuyId - GroupBuy ID
   * @param {number} userId - User ID
   * @returns {Promise<Object>} Delivery status object
   */
  getBuyerDelivery: async (groupbuyId, userId) => {
    try {
      console.log('📤 Fetching delivery status:', { groupbuyId, userId });
      
      const response = await deliveryApi.get(
        `/ui/deliveries/${groupbuyId}/buyers/${userId}`
      );
      
      console.log('✅ Delivery status fetched:', response.data);
      return response.data;
    } catch (error) {
      console.error('❌ Error fetching delivery status:', {
        groupbuyId,
        userId,
        error: error.message,
        response: error.response?.data,
      });
      
      // Handle specific error cases
      if (error.response?.status === 404) {
        // No delivery record found - this might be expected
        console.log('ℹ️ No delivery record found for this group/user');
        return null; // Return null instead of throwing
      }
      
      let errorMessage = 'Failed to fetch delivery status';
      
      if (error.response?.data?.detail) {
        errorMessage = typeof error.response.data.detail === 'string'
          ? error.response.data.detail
          : JSON.stringify(error.response.data.detail);
      } else if (error.code === 'ECONNREFUSED' || error.code === 'ERR_NETWORK') {
        errorMessage = 'Cannot connect to Delivery Service. Please check if the service is running.';
      } else if (error.code === 'ECONNABORTED') {
        errorMessage = 'Request timeout. Delivery Service is not responding.';
      }
      
      throw new Error(errorMessage);
    }
  },

  /**
   * Submit buyer's decision (confirm or fail)
   * @param {number} groupbuyId - GroupBuy ID
   * @param {number} userId - User ID
   * @param {string} decision - "confirm" or "fail"
   * @returns {Promise<Object>} Response object
   */
  submitBuyerDecision: async (groupbuyId, userId, decision) => {
    // Validate decision parameter
    if (!['confirm', 'fail'].includes(decision)) {
      throw new Error(`Invalid decision: "${decision}". Must be "confirm" or "fail".`);
    }

    try {
      console.log('📤 Submitting buyer decision:', { groupbuyId, userId, decision });
      
      const response = await deliveryApi.post(
        `/ui/deliveries/${groupbuyId}/buyers/${userId}/decision`,
        { decision }
      );
      
      console.log('✅ Decision submitted:', response.data);
      return response.data;
    } catch (error) {
      console.error('❌ Error submitting decision:', {
        groupbuyId,
        userId,
        decision,
        error: error.message,
        response: error.response?.data,
      });
      
      let errorMessage = 'Failed to submit decision';
      
      if (error.response?.status === 400) {
        errorMessage = 'Invalid request. Please check the delivery status.';
      } else if (error.response?.status === 404) {
        errorMessage = 'Delivery record not found.';
      } else if (error.response?.data?.detail) {
        errorMessage = typeof error.response.data.detail === 'string'
          ? error.response.data.detail
          : JSON.stringify(error.response.data.detail);
      } else if (error.code === 'ECONNREFUSED' || error.code === 'ERR_NETWORK') {
        errorMessage = 'Cannot connect to Delivery Service. Please check if the service is running.';
      } else if (error.code === 'ECONNABORTED') {
        errorMessage = 'Request timeout. Delivery Service is not responding.';
      }
      
      throw new Error(errorMessage);
    }
  },

  /**
   * Health check for Delivery Service
   * @returns {Promise<boolean>} True if service is healthy
   */
  healthCheck: async () => {
    try {
      const response = await deliveryApi.get('/health', { timeout: 3000 });
      console.log('✅ Delivery Service is healthy');
      return response.status === 200;
    } catch (error) {
      console.error('❌ Delivery Service health check failed:', error.message);
      return false;
    }
  },

  /**
   * Get all deliveries for a buyer (optional utility method)
   * @param {number} userId - User ID
   * @returns {Promise<Array>} Array of delivery records
   */
  getBuyerDeliveries: async (userId) => {
    try {
      console.log('📤 Fetching all deliveries for user:', userId);
      
      // Note: This endpoint might not exist in your API yet
      // Include it only if your backend supports it
      const response = await deliveryApi.get(`/ui/deliveries/buyers/${userId}`);
      
      console.log('✅ User deliveries fetched:', response.data);
      return response.data;
    } catch (error) {
      console.error('❌ Error fetching user deliveries:', error);
      
      if (error.response?.status === 404) {
        return []; // No deliveries found
      }
      
      throw new Error('Failed to fetch user deliveries');
    }
  }
};

export default deliveryService;