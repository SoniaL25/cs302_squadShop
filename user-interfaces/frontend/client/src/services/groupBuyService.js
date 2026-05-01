import axios from 'axios';

const GROUPBUY_API_URL = process.env.REACT_APP_GROUPBUY_API_URL || 'http://user-service-alb-1831695557.ap-southeast-1.elb.amazonaws.com';
console.log("GROUPBUY_API_URL =", GROUPBUY_API_URL);

const GRAPHQL_URL =
  process.env.REACT_APP_GRAPHQL_URL ||
  "http://user-service-alb-1831695557.ap-southeast-1.elb.amazonaws.com/graphql";


console.log("GROUPBUY_API_URL =", GROUPBUY_API_URL);
console.log("GRAPHQL_URL =", GRAPHQL_URL);

// Create axios instance with default config
const groupBuyApi = axios.create({
  baseURL: GROUPBUY_API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add request interceptor to include auth token
groupBuyApi.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Group Buy API Methods
export const groupBuyService = {

// 🆕 Fetch all group buys via GraphQL
    getAllGroupBuys: async () => {
      const query = `
        query ListGroups {
          listGroups {
            id
            name
            description
            price
            stock
            image
            closingDate
            currentOrders
            targetOrders
            status
            products
          }
        }
      `;
      try {
        const response = await axios.post(GRAPHQL_URL, { query });
        return response.data.data.listGroups;
      } catch (error) {
        console.error("❌ Error fetching group buys via GraphQL:", error);
        throw error;
      }
    },

  // Create a new group buy
  createGroupBuy: async (data) => {
    try {
      const response = await groupBuyApi.post('/group/payment-session', {
        user_id: data.user_id,
        product_id: data.product_id,
        product_quantity: data.product_quantity,
        max_participants: data.max_participants,
      });
      return response.data;
    } catch (error) {
      console.error('Error creating group buy:', error);
      throw error.response?.data || error.message;
    }
  },

  // Join an existing group buy
  joinGroupBuy: async (data) => {
    try {
      const response = await groupBuyApi.post('/group/join-payment-session', {
        user_id: data.user_id,
        group_id: data.group_id,
        product_id: data.product_id,
        product_quantity: data.product_quantity,
      });
      return response.data;
    } catch (error) {
      console.error('Error joining group buy:', error);
      throw error.response?.data || error.message;
    }
  },

  // Leave a group buy
  leaveGroupBuy: async (data) => {
    try {
      const response = await groupBuyApi.post('/group/leave', {
        user_id: data.user_id,
        group_id: data.group_id,
      });
      return response.data;
    } catch (error) {
      console.error('Error leaving group buy:', error);
      throw error.response?.data || error.message;
    }
  },

  // Leave a group (separate parameters version) - ADD THIS
  leaveGroup: async (userId, groupId) => {
    try {
      console.log('🚪 Leaving group:', { user_id: userId, group_id: groupId });

      const response = await groupBuyApi.post('/group/leave', {
        user_id: userId,
        group_id: groupId,
      });

      console.log('✅ Successfully left group:', response.data);
      return response.data;
    } catch (error) {
      console.error('❌ Error leaving group:', error);
      throw error;
    }
  },

  // Get a specific group buy
  getGroupBuy: async (groupId) => {
    try {
      const response = await groupBuyApi.get(`/group/${groupId}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching group buy:', error);
      throw error.response?.data || error.message;
    }
  },

  

  // Get all group buys
  // getAllGroupBuys: async () => {
  //   try {
  //     const response = await groupBuyApi.get('/group/all');
  //     return response.data;
  //   } catch (error) {
  //     console.error('Error fetching all group buys:', error);
  //     throw error.response?.data || error.message;
  //   }
  // },

  // Get user's group buys
  getUserGroupBuys: async (userId) => {
    try {
      const response = await groupBuyApi.get(`/group/user/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching user group buys:', error);
      throw error.response?.data || error.message;
    }
  },

  // Search group buys
  searchGroupBuys: async (filters = {}) => {
    try {
      const params = new URLSearchParams();
      if (filters.product_name) params.append('product_name', filters.product_name);
      if (filters.status) params.append('status', filters.status);
      if (filters.seller_email) params.append('seller_email', filters.seller_email);

      const response = await groupBuyApi.get(`/group/search?${params.toString()}`);
      return response.data;
    } catch (error) {
      console.error('Error searching group buys:', error);
      throw error.response?.data || error.message;
    }
  },

  // Get user's payment links
  getUserPaymentLinks: async (userId) => {
    try {
      console.log('📤 Fetching payment links for user:', userId);

      const response = await groupBuyApi.get(`/users/${userId}/payment-links`);

      console.log('✅ Payment links fetched:', response.data);
      return response.data;
    } catch (error) {
      console.error('❌ Error fetching payment links:', error);

      if (error.code === 'ECONNREFUSED' || error.code === 'ERR_NETWORK') {
        return { user_id: userId, payments: [] };
      }

      throw new Error(error.response?.data?.detail || error.message || 'Failed to fetch payment links');
    }
  },

  // Get payment status (for polling)
  getPaymentStatus: async (data) => {
    try {
      console.log('📤 Checking payment status:', data);

      const response = await groupBuyApi.post('/group/payment-status', {
        user_id: data.user_id,
        temp_id: data.temp_id,
      });

      console.log('✅ Payment status:', response.data);
      return response.data;
    } catch (error) {
      console.error('❌ Error checking payment status:', error);
      throw error.response?.data || error.message;
    }
  },
};


export default groupBuyService;