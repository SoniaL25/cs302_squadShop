const { gql } = require('apollo-server-express');

const typeDefs = gql`
  # ==================== CATALOG TYPES ====================
  type Group {
    id: ID!
    name: String!
    description: String!
    price: Float!
    stock: Int!
    closingDate: String!
    currentOrders: Int!
    targetOrders: Int!
    status: String!
    image: String
    products: [String!]!
  }

  type StockResponse {
    available: Boolean!
    remainingStock: Int!
  }

  input StockInput {
    productId: ID!
    quantity: Int!
  }

  # ==================== USER TYPES ====================
  type User {
    id: Int!
    email: String!
    name: String!
    picture: String
    google_id: String
  }

  type UserListResponse {
    users: [User!]!
  }

  input CreateUserInput {
    email: String!
    name: String!
    picture: String
    google_id: String!
  }

  type UserAddress {
    user_id: Int!
    street: String!
    city: String!
    state: String!
    postal_code: String!
    country: String!
  }

  input UserAddressInput {
    user_id: Int!
    street: String!
    city: String!
    state: String!
    postal_code: String!
    country: String!
  }

  

  # ==================== QUERIES ====================
  type Query {
    # Catalog Queries - Products/Groups
    getGroup(id: ID!): Group
    listGroups: [Group!]!
    checkStock(productId: ID!, quantity: Int!): StockResponse!
    
    # User Queries
    getUserById(id: Int!): User
    getUserByGoogleId(googleId: String!): User
    listUsers: UserListResponse!
    getUserAddress(userId: Int!): UserAddress
  }

  # ==================== MUTATIONS ====================
  type Mutation {
    # Catalog Mutations - Stock Management
    reserveStock(input: StockInput!): StockResponse!
    reduceStock(input: StockInput!): StockResponse!
    releaseStock(input: StockInput!): StockResponse!
    
    # User Mutations
    createUser(input: CreateUserInput!): User!
    AddUserAddress(input: UserAddressInput!): UserAddress!
  }
`;

module.exports = typeDefs;