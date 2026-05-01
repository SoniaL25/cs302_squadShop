const grpc = require('@grpc/grpc-js');
const protoLoader = require('@grpc/proto-loader');
const path = require('path');

// ==================== LOAD PROTO FILES ====================

// Load Catalog Proto
const CATALOG_PROTO_PATH = path.join(__dirname, 'protos/catalog.proto');
const catalogPackageDefinition = protoLoader.loadSync(CATALOG_PROTO_PATH, {
  keepCase: true,
  longs: String,
  enums: String,
  defaults: true,
  oneofs: true,
});
const catalogProto = grpc.loadPackageDefinition(catalogPackageDefinition).catalog;

// Load User Proto
const USER_PROTO_PATH = path.join(__dirname, 'protos/user.proto');
const userPackageDefinition = protoLoader.loadSync(USER_PROTO_PATH, {
  keepCase: true,
  longs: String,
  enums: String,
  defaults: true,
  oneofs: true,
});
const userProto = grpc.loadPackageDefinition(userPackageDefinition).userservice;

// ==================== ENVIRONMENT VARIABLES ====================

const CATALOG_GRPC_HOST = process.env.CATALOG_GRPC_HOST || 'localhost';
const CATALOG_GRPC_PORT = process.env.CATALOG_GRPC_PORT || '9090';
const USER_GRPC_HOST = process.env.USER_GRPC_HOST || 'localhost';
const USER_GRPC_PORT = process.env.USER_GRPC_PORT || '50051';

// ==================== CREATE GRPC CLIENTS ====================

// Create Catalog gRPC Client
const catalogClient = new catalogProto.CatalogService(
  `${CATALOG_GRPC_HOST}:${CATALOG_GRPC_PORT}`,
  grpc.credentials.createInsecure()
);

// Create User gRPC Client
const userClient = new userProto.UserService(
  `${USER_GRPC_HOST}:${USER_GRPC_PORT}`,
  grpc.credentials.createInsecure()
);

// ==================== PROMISIFY GRPC CALLS ====================

// Promisify Catalog gRPC Calls
const promisifyCatalogGrpcCall = (method, params) => {
  return new Promise((resolve, reject) => {
    catalogClient[method](params, (error, response) => {
      if (error) {
        console.error(`Catalog gRPC ${method} error:`, error);
        reject(error);
      } else {
        resolve(response);
      }
    });
  });
};

// Promisify User gRPC Calls
const promisifyUserGrpcCall = (method, params) => {
  return new Promise((resolve, reject) => {
    userClient[method](params, (error, response) => {
      if (error) {
        console.error(`User gRPC ${method} error:`, error);
        reject(error);
      } else {
        resolve(response);
      }
    });
  });
};

// ==================== MOCK DATA ====================

// Mock data for catalog (when database is empty)
// const mockProducts = [
//   {
//     id: 'P001',
//     name: 'Nintendo Switch',
//     description: 'Portable hybrid gaming console with Joy-Con controllers',
//     price: 450.00,
//     stock: 50
//   },
//   {
//     id: 'P002',
//     name: 'PlayStation 5',
//     description: 'Next-generation gaming console with 4K graphics',
//     price: 799.00,
//     stock: 20
//   },
//   {
//     id: 'P003',
//     name: 'Xbox Series X',
//     description: 'Microsoft\'s most powerful gaming console',
//     price: 699.00,
//     stock: 30
//   },
//   {
  //   id: 'P004',
  //   name: 'Steam Deck',
  //   description: 'Handheld gaming PC by Valve',
  //   price: 549.00,
  //   stock: 25
  // },
  // {
  //   id: 'P005',
  //   name: 'Nintendo Joy-Cons',
  //   description: 'Wireless controllers for Nintendo Switch',
  //   price: 79.99,
  //   stock: 100
  // },
  // {
  //   id: 'P006',
  //   name: 'Apple AirPods Pro',
  //   description: 'Active noise cancellation wireless earbuds',
  //   price: 249.00,
  //   stock: 75
  // },
  // {
//     id: 'P007',
//     name: 'Samsung Galaxy Buds',
//     description: 'Premium wireless earbuds with great sound',
//     price: 149.99,
//     stock: 60
//   },
//   {
//     id: 'P008',
//     name: 'Mechanical Keyboard RGB',
//     description: 'Gaming keyboard with RGB backlighting',
//     price: 129.99,
//     stock: 40
//   }
// ];

// ==================== HELPER FUNCTIONS ====================

const getClosingDate = () => {
  const date = new Date();
  date.setDate(date.getDate() + 7);
  return date.toISOString();
};

const getRandomImage = (seed) => {
  const images = [
    'https://images.unsplash.com/photo-1578985545062-69928b1d9587',
    'https://images.unsplash.com/photo-1619566636858-adf3ef46400b',
    'https://images.unsplash.com/photo-1566478989037-eec170784d0b',
    'https://images.unsplash.com/photo-1525507119028-ed4c629a60a3',
    'https://images.unsplash.com/photo-1560253023-3ec5d502959f',
    'https://images.unsplash.com/photo-1505740420928-5e560c06d30e',
    'https://images.unsplash.com/photo-1491553895911-0055eca6402d',
    'https://images.unsplash.com/photo-1587829741301-dc798b83add3',
  ];
  const index = parseInt(seed.replace(/\D/g, '') || '0') % images.length;
  return `${images[index]}?w=800`;
};

// ==================== RESOLVERS ====================

const resolvers = {
  Query: {
    // ==================== CATALOG QUERIES ====================

    /**
     * Get a single product/group by ID
     * Used by: GroupDetailPage to fetch product details
     */
    getGroup: async (_, { id }) => {
      try {
        console.log('🔍 Fetching product:', id);

        const product = await promisifyCatalogGrpcCall('GetProduct', {
          productId: id,
          id: id
        });

        const stockInfo = await promisifyCatalogGrpcCall('CheckStock', {
          productId: id,
          quantity: 0,
        });

        console.log('✅ Product found:', product);

        return {
          id: product.id,
          name: product.name,
          description: product.description,
          price: product.price,
          stock: product.stock,
          closingDate: getClosingDate(),
          currentOrders: product.stock - stockInfo.remainingStock,
          targetOrders: product.stock,
          status: 'open',
          image: getRandomImage(product.id),
          products: [product.name],
        };
      } catch (error) {
        console.error('Error in getGroup:', error);

        // // Fallback to mock data
        // const mockProduct = mockProducts.find(p => p.id === id);
        // if (mockProduct) {
        //   console.log('⚠️  Using mock data for product:', id);
        //   return {
        //     id: mockProduct.id,
        //     name: mockProduct.name,
        //     description: mockProduct.description,
        //     price: mockProduct.price,
        //     stock: mockProduct.stock,
        //     closingDate: getClosingDate(),
        //     currentOrders: Math.floor(mockProduct.stock * 0.3),
        //     targetOrders: mockProduct.stock,
        //     status: 'open',
        //     image: getRandomImage(mockProduct.id),
        //     products: [mockProduct.name],
        //   };
        // }

        throw new Error(`Failed to get product: ${error.message}`);
      }
    },

    /**
     * List all products
     * Note: ExplorePage no longer uses this - it fetches from Group Buy Service
     * This is kept for backward compatibility or other use cases
     */
    listGroups: async () => {
      try {
        console.log('🔍 Attempting to fetch products from Catalog gRPC service...');
        const response = await promisifyCatalogGrpcCall('ListProducts', {});

        if (response.products && response.products.length > 0) {
          console.log(`✅ Found ${response.products.length} products from Catalog gRPC service`);

          const groups = await Promise.all(
            response.products.map(async (product) => {
              try {
                const stockInfo = await promisifyCatalogGrpcCall('CheckStock', {
                  productId: product.id,
                  quantity: 0,
                });

                return {
                  id: product.id,
                  name: product.name,
                  description: product.description,
                  price: product.price,
                  stock: product.stock,
                  closingDate: getClosingDate(),
                  currentOrders: product.stock - stockInfo.remainingStock,
                  targetOrders: product.stock,
                  status: 'open',
                  image: getRandomImage(product.id),
                  products: [product.name],
                };
              } catch (error) {
                console.error(`Error processing product ${product.id}:`, error);
                return null;
              }
            })
          );

          return groups.filter(g => g !== null);
        }

        // console.log('⚠️  No products from Catalog gRPC service, using mock data');
        // return mockProducts.map(product => ({
        //   id: product.id,
        //   name: product.name,
        //   description: product.description,
        //   price: product.price,
        //   stock: product.stock,
        //   closingDate: getClosingDate(),
        //   currentOrders: Math.floor(product.stock * 0.3),
        //   targetOrders: product.stock,
        //   status: 'open',
        //   image: getRandomImage(product.id),
        //   products: [product.name],
        // }));

      } catch (error) {
        console.error('❌ Error in listGroups:', error);
        // console.log('⚠️  Falling back to mock data due to error');

        // return mockProducts.map(product => ({
        //   id: product.id,
        //   name: product.name,
        //   description: product.description,
        //   price: product.price,
        //   stock: product.stock,
        //   closingDate: getClosingDate(),
        //   currentOrders: Math.floor(product.stock * 0.3),
        //   targetOrders: product.stock,
        //   status: 'open',
        //   image: getRandomImage(product.id),
        //   products: [product.name],
        // }));
      }
    },

    /**
     * Check stock availability for a product
     */
    checkStock: async (_, { productId, quantity }) => {
      try {
        const response = await promisifyCatalogGrpcCall('CheckStock', {
          productId,
          quantity,
        });
        return response;
      } catch (error) {
        console.error('Error in checkStock:', error);

        // const mockProduct = mockProducts.find(p => p.id === productId);
        // if (mockProduct) {
        //   console.log('⚠️  Using mock stock data for:', productId);
        //   return {
        //     available: quantity <= mockProduct.stock,
        //     remainingStock: mockProduct.stock
        //   };
        // }

        throw new Error(`Failed to check stock: ${error.message}`);
      }
    },

    // ==================== USER QUERIES ====================

    /**
     * Get user by numeric ID
     */
    getUserById: async (_, { id }) => {
      try {
        console.log('🔍 Fetching user by ID:', id);
        const user = await promisifyUserGrpcCall('GetUserById', { id });
        console.log('✅ Found user:', user);
        return user;
      } catch (error) {
        console.error('❌ Error in getUserById:', error);
        throw new Error(`Failed to get user: ${error.message}`);
      }
    },

    /**
     * Get user by Google ID (used after OAuth)
     */
    getUserByGoogleId: async (_, { googleId }) => {
      try {
        console.log('🔍 Fetching user by Google ID:', googleId);
        const user = await promisifyUserGrpcCall('GetUserByGoogleId', {
          google_id: googleId
        });
        console.log('✅ Found user:', user);
        return user;
      } catch (error) {
        console.error('❌ Error in getUserByGoogleId:', error);
        throw new Error(`Failed to get user by Google ID: ${error.message}`);
      }
    },

    /**
     * List all users
     */
    listUsers: async () => {
      try {
        console.log('🔍 Fetching all users...');
        const response = await promisifyUserGrpcCall('ListUsers', {});
        console.log(`✅ Found ${response.users?.length || 0} users`);
        return response;
      } catch (error) {
        console.error('❌ Error in listUsers:', error);
        return { users: [] };
      }
    },

    /**
 * Get user address
 */
    getUserAddress: async (_, { userId }) => {
      try {
        console.log('🔍 Fetching address for user:', userId);
        const addr = await promisifyUserGrpcCall('GetUserAddress', { id: userId });

        if (!addr || !addr.id) {
          console.log('⚠️ No address found for user:', userId);
          return null;
        }

        // Map proto → GraphQL expected shape
        const mapped = {
          user_id: addr.id,
          street: addr.street,
          city: addr.city,
          state: addr.state,
          postal_code: addr.postal_code,
          country: addr.country,
        };

        console.log('✅ Found address (mapped):', mapped);
        return mapped;
      } catch (error) {
        console.error('❌ Error in getUserAddress:', error);
        return null;
      }
    },
  },

  Mutation: {
    // ==================== CATALOG MUTATIONS ====================

    /**
     * Reserve stock for a product (temporary hold)
     */
    reserveStock: async (_, { input }) => {
      try {
        const response = await promisifyCatalogGrpcCall('ReserveStock', {
          productId: input.productId,
          quantity: input.quantity,
        });
        return response;
      } catch (error) {
        console.error('Error in reserveStock:', error);

        // const mockProduct = mockProducts.find(p => p.id === input.productId);
        // if (mockProduct) {
        //   console.log('⚠️  Using mock reserve for:', input.productId);
        //   return {
        //     available: input.quantity <= mockProduct.stock,
        //     remainingStock: mockProduct.stock - input.quantity
        //   };
        // }

        throw new Error(`Failed to reserve stock: ${error.message}`);
      }
    },

    /**
     * Reduce stock permanently (after successful purchase)
     */
    reduceStock: async (_, { input }) => {
      try {
        const response = await promisifyCatalogGrpcCall('ReduceStock', {
          productId: input.productId,
          quantity: input.quantity,
        });
        return response;
      } catch (error) {
        console.error('Error in reduceStock:', error);

        // const mockProduct = mockProducts.find(p => p.id === input.productId);
        // if (mockProduct) {
        //   console.log('⚠️  Using mock reduce for:', input.productId);
        //   mockProduct.stock -= input.quantity;
        //   return {
        //     available: true,
        //     remainingStock: mockProduct.stock
        //   };
        // }

        throw new Error(`Failed to reduce stock: ${error.message}`);
      }
    },

    /**
     * Release reserved stock (cancel reservation)
     */
    releaseStock: async (_, { input }) => {
      try {
        const response = await promisifyCatalogGrpcCall('ReleaseStock', {
          productId: input.productId,
          quantity: input.quantity,
        });
        return response;
      } catch (error) {
        console.error('Error in releaseStock:', error);

        // const mockProduct = mockProducts.find(p => p.id === input.productId);
        // if (mockProduct) {
        //   console.log('⚠️  Using mock release for:', input.productId);
        //   mockProduct.stock += input.quantity;
        //   return {
        //     available: true,
        //     remainingStock: mockProduct.stock
        //   };
        // }

        throw new Error(`Failed to release stock: ${error.message}`);
      }
    },

    // ==================== USER MUTATIONS ====================

    /**
     * Create a new user (called after Google OAuth)
     */
    // createUser: async (_, { input }) => {
    //   try {
    //     console.log('🔍 Creating user:', input);
    //     const user = await promisifyUserGrpcCall('CreateUser', {
    //       email: input.email,
    //       name: input.name,
    //       picture: input.picture || '',
    //       google_id: input.google_id,
    //     });
    //     console.log('✅ User created:', user);
    //     return user;
    //   } catch (error) {
    //     console.error('❌ Error in createUser:', error);
    //     throw new Error(`Failed to create user: ${error.message}`);
    //   }
    // },
    


    createUser: async (_, { input }) => {
  try {
    console.log('🔍 Creating user:', input);

    const user = await promisifyUserGrpcCall('CreateUser', {
      email: input.email,
      name: input.name,
      picture: input.picture || '',
      google_id: input.google_id,
    });

    // 🧩 If user-service didn't return a valid user, create a fallback
    if (!user || !user.id) {
      console.warn('⚠️ User-service returned null, returning fallback user object.');
      return {
        id: '0',
        email: input.email,
        name: input.name,
        picture: input.picture || '',
        google_id: input.google_id,
      };
    }

    console.log('✅ User created successfully:', user);
    return user;
  } catch (error) {
    console.error('❌ Error in createUser:', error);

    // Return a minimal safe fallback so GraphQL doesn't crash
    return {
      id: '0',
      email: input.email,
      name: input.name,
      picture: input.picture || '',
      google_id: input.google_id,
    };
  }
},

    /**
 * Create or update user address
 */
    AddUserAddress: async (_, { input }) => {
      try {
        console.log('💾 Creating/updating address:', input);
        const addr = await promisifyUserGrpcCall('AddUserAddress', {
          id: input.user_id,  // gRPC expects "id"
          street: input.street,
          city: input.city,
          state: input.state,
          postal_code: input.postal_code,
          country: input.country,
        });

        // Map proto → GraphQL expected shape
        const mapped = {
          user_id: addr.id,
          street: addr.street,
          city: addr.city,
          state: addr.state,
          postal_code: addr.postal_code,
          country: addr.country,
        };

        console.log('✅ Address saved (mapped):', mapped);
        return mapped;
      } catch (error) {
        console.error('❌ Error in AddUserAddress:', error);
        throw new Error(`Failed to save address: ${error.message}`);
      }
    },
  },
};

module.exports = resolvers;
