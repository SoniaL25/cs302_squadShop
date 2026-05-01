import React, { createContext, useContext, useState, useEffect } from 'react';
import { useLazyQuery, useMutation } from '@apollo/client';
import { GET_USER_BY_GOOGLE_ID, CREATE_USER } from '../graphql/queries';

const AppContext = createContext();

export const useApp = () => {
  const context = useContext(AppContext);
  if (!context) throw new Error('useApp must be used within AppProvider');
  return context;
};

export const AppProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [favorites, setFavorites] = useState([]);
  const [cart, setCart] = useState([]);
  const [orders, setOrders] = useState([]);
  const [selectedGroup, setSelectedGroup] = useState(null);
  const [accessToken, setAccessToken] = useState(null);

  // GraphQL queries/mutations
  const [getUserByGoogleId] = useLazyQuery(GET_USER_BY_GOOGLE_ID);
  const [createUser] = useMutation(CREATE_USER);

  // Check for existing session on mount
  useEffect(() => {
    const token = localStorage.getItem('access_token');
    const storedUser = localStorage.getItem('user');

    if (token && storedUser) {
      setAccessToken(token);
      const userData = JSON.parse(storedUser);

      // Ensure ID is a number
      if (userData.id) {
        userData.id = parseInt(userData.id);
      }

      console.log('📦 Loaded user from localStorage:', userData);
      console.log('🔢 User ID type:', typeof userData.id, 'Value:', userData.id);

      setUser(userData);
      loadMockOrders();

      // If user doesn't have numeric ID, fetch from backend
      if (!userData.id || isNaN(userData.id)) {
        console.log('⚠️ User missing valid numeric ID, fetching from backend...');
        fetchOrCreateUser(userData);
      }
    }
  }, []);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    const storedUser = localStorage.getItem('user');

    if (token && storedUser) {
      setAccessToken(token);
      const userData = JSON.parse(storedUser);
      setUser(userData);
      loadMockOrders();

      if (!userData.id || isNaN(Number(userData.id))) {
        const pending = JSON.parse(localStorage.getItem('user_pending') || '{}');
        if (pending.google_id) {
          fetchOrCreateUser(pending);
        }
      }
    }

    // ✅ Debug print user info from localStorage
    console.log('=== USER DEBUG INFO ===');
    const rawUser = localStorage.getItem('user');
    console.log('Raw stored user:', rawUser);

    if (rawUser) {
      const user = JSON.parse(rawUser);
      console.log('Parsed user:', user);
      console.log('ID:', user.id);
      console.log('ID Type:', typeof user.id);
      console.log('Is Valid Number:', !isNaN(parseInt(user.id)));
      console.log('Parsed ID:', parseInt(user.id));
    }

    const tokenCheck = localStorage.getItem('access_token');
    console.log('Access Token exists:', !!tokenCheck);

  }, []); // <-- end useEffect


  const handleGoogleLogin = () => {
    // window.location.href = 'http://localhost:8002/auth/google/login';
    window.location.href = 'http://user-service-alb-1831695557.ap-southeast-1.elb.amazonaws.com/auth/google/login';

  };

  // Fetch user from database or create if doesn't exist
  // const fetchOrCreateUser = async (authUser) => {
  //   try {
  //     console.log('🔍 Fetching user from database with Google ID:', authUser.google_id);

  //     // Try to get existing user
  //     const { data: userData } = await getUserByGoogleId({
  //       variables: { googleId: authUser.google_id }
  //     });

  //     if (userData?.getUserByGoogleId) {
  //       console.log('✅ Found existing user:', userData.getUserByGoogleId);

  //       // IMPORTANT: Ensure ID is parsed as integer
  //       const dbUser = {
  //         id: parseInt(userData.getUserByGoogleId.id), // ✅ Parse as integer
  //         name: userData.getUserByGoogleId.name,
  //         email: userData.getUserByGoogleId.email,
  //         picture: userData.getUserByGoogleId.picture,
  //         google_id: userData.getUserByGoogleId.google_id
  //       };

  //       console.log('🔢 Database user ID type:', typeof dbUser.id, 'Value:', dbUser.id);

  //       setUser(dbUser);
  //       localStorage.setItem('user', JSON.stringify(dbUser));
  //     } else {
  //       // User doesn't exist, create new one
  //       console.log('⚠️ User not found, creating new user...');

  //       const { data: newUserData } = await createUser({
  //         variables: {
  //           input: {
  //             email: authUser.email,
  //             name: authUser.name,
  //             picture: authUser.picture || '',
  //             google_id: authUser.google_id
  //           }
  //         }
  //       });

  //       if (newUserData?.createUser) {
  //         console.log('✅ Created new user:', newUserData.createUser);

  //         // IMPORTANT: Ensure ID is parsed as integer
  //         const dbUser = {
  //           id: parseInt(newUserData.createUser.id), // ✅ Parse as integer
  //           name: newUserData.createUser.name,
  //           email: newUserData.createUser.email,
  //           picture: newUserData.createUser.picture,
  //           google_id: newUserData.createUser.google_id
  //         };

  //         console.log('🔢 New user ID type:', typeof dbUser.id, 'Value:', dbUser.id);

  //         setUser(dbUser);
  //         localStorage.setItem('user', JSON.stringify(dbUser));
  //       }
  //     }
  //   } catch (error) {
  //     console.error('❌ Error fetching/creating user:', error);

  //     // Fallback: Try to parse existing ID or use Google ID
  //     console.log('⚠️ Attempting fallback...');
  //     const fallbackUser = {
  //       id: authUser.id ? parseInt(authUser.id) : null,
  //       name: authUser.name,
  //       email: authUser.email,
  //       picture: authUser.picture,
  //       google_id: authUser.google_id
  //     };

  //     console.log('🔢 Fallback user ID:', fallbackUser.id, typeof fallbackUser.id);

  //     setUser(fallbackUser);
  //     localStorage.setItem('user', JSON.stringify(fallbackUser));
  //   }
  // };

  const fetchOrCreateUser = async (authUser) => {
  try {
    console.log('🔍 Fetching user from database with Google ID:', authUser.google_id);

    let userData;
    try {
      // Try to get existing user
      const response = await getUserByGoogleId({
        variables: { googleId: authUser.google_id },
      });
      userData = response.data;
    } catch (err) {
      console.warn('⚠️ User lookup failed or not found, continuing to create user...');
      userData = null;
    }

    if (userData?.getUserByGoogleId) {
      console.log('✅ Found existing user:', userData.getUserByGoogleId);

      const dbUser = {
        id: parseInt(userData.getUserByGoogleId.id),
        name: userData.getUserByGoogleId.name,
        email: userData.getUserByGoogleId.email,
        picture: userData.getUserByGoogleId.picture,
        google_id: userData.getUserByGoogleId.google_id,
      };

      setUser(dbUser);
      localStorage.setItem('user', JSON.stringify(dbUser));
      return;
    }

    // 🧱 If no user found, create new one
    console.log('⚠️ User not found, creating new user...');
    const { data: newUserData } = await createUser({
      variables: {
        input: {
          email: authUser.email,
          name: authUser.name,
          picture: authUser.picture || '',
          google_id: authUser.google_id,
        },
      },
    });

    if (newUserData?.createUser) {
      console.log('✅ Created new user:', newUserData.createUser);

      const dbUser = {
        id: parseInt(newUserData.createUser.id),
        name: newUserData.createUser.name,
        email: newUserData.createUser.email,
        picture: newUserData.createUser.picture,
        google_id: newUserData.createUser.google_id,
      };

      setUser(dbUser);
      localStorage.setItem('user', JSON.stringify(dbUser));
      return;
    }
  } catch (error) {
    console.error('❌ Error fetching/creating user:', error);
    console.log('⚠️ Using fallback user data...');

    const fallbackUser = {
      id: authUser.id ? parseInt(authUser.id) : null,
      name: authUser.name,
      email: authUser.email,
      picture: authUser.picture,
      google_id: authUser.google_id,
    };

    setUser(fallbackUser);
    localStorage.setItem('user', JSON.stringify(fallbackUser));
  }
};

  const handleAuthCallback = async (authData) => {
    console.log('🔐 Handling auth callback:', authData);

    // Store access token
    localStorage.setItem('access_token', authData.access_token);
    setAccessToken(authData.access_token);

    // Prepare user data from OAuth response
    const googleUser = {
      email: authData.user.email,
      name: authData.user.name,
      picture: authData.user.picture,
      google_id: authData.user.google_id,
      // Include ID if available from backend
      ...(authData.user.id && { id: parseInt(authData.user.id) })
    };

    console.log('👤 Google user data:', googleUser);

    // Fetch or create user in database to get numeric ID
    await fetchOrCreateUser(googleUser);

    loadMockOrders();
  };

  const logout = () => {
    console.log('🚪 Logging out...');
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    setUser(null);
    setAccessToken(null);
    setCart([]);
    setOrders([]);
    setFavorites([]);
  };

  const loadMockOrders = () => {
    setOrders([
      // {
      //   id: '0001',
      //   groupName: "Everyone's Favorite CNY Snacks",
      //   products: ['Pineapple Tarts'],
      //   quantity: 10,
      //   total: 100,
      //   collectionMethod: 'Delivery',
      //   orderDate: '2025-02-20',
      //   status: 'unpaid'
      // },
      // {
      //   id: '0002',
      //   groupName: 'Fruits in Serangoon',
      //   products: ['Apples (2/pack)'],
      //   quantity: 50,
      //   total: 150,
      //   collectionMethod: 'Delivery',
      //   orderDate: '2025-02-15',
      //   status: 'paid'
      // },
      // {
      //   id: '0003',
      //   groupName: 'United Tokyo',
      //   products: ['Hakuma Wrap Wide Pants'],
      //   quantity: 1,
      //   total: 714,
      //   collectionMethod: 'Delivery',
      //   orderDate: '2025-02-11',
      //   status: 'shipped'
      // },
      // {
      //   id: '0005',
      //   groupName: 'Hamilton Musical Merchandise',
      //   products: ['Playbill Program'],
      //   quantity: 2,
      //   total: 100,
      //   collectionMethod: 'Delivery',
      //   orderDate: '2025-01-18',
      //   status: 'arrived'
      // }
    ]);
  };

  const value = {
    user,
    handleGoogleLogin,
    handleAuthCallback,
    logout,
    favorites,
    setFavorites,
    cart,
    setCart,
    orders,
    setOrders,
    selectedGroup,
    setSelectedGroup,
    accessToken
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
};