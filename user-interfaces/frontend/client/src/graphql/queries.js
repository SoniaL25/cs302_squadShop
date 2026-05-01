import { gql } from '@apollo/client';

// ==================== CATALOG QUERIES ====================
export const LIST_PRODUCTS = gql`
  query ListProducts {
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

export const GET_GROUP = gql`
  query GetGroup($id: ID!) {
    getGroup(id: $id) {
      id
      name
      description
      price
      stock
      closingDate
      currentOrders
      targetOrders
      status
      image
      products
    }
  }
`;

export const CHECK_STOCK = gql`
  query CheckStock($productId: ID!, $quantity: Int!) {
    checkStock(productId: $productId, quantity: $quantity) {
      available
      remainingStock
    }
  }
`;

// ==================== CATALOG MUTATIONS ====================
export const RESERVE_STOCK = gql`
  mutation ReserveStock($input: StockInput!) {
    reserveStock(input: $input) {
      available
      remainingStock
    }
  }
`;

export const REDUCE_STOCK = gql`
  mutation ReduceStock($input: StockInput!) {
    reduceStock(input: $input) {
      available
      remainingStock
    }
  }
`;

export const RELEASE_STOCK = gql`
  mutation ReleaseStock($input: StockInput!) {
    releaseStock(input: $input) {
      available
      remainingStock
    }
  }
`;

// ==================== USER QUERIES ====================
export const GET_USER_BY_ID = gql`
  query GetUserById($id: Int!) {
    getUserById(id: $id) {
      id
      email
      name
      picture
      google_id
    }
  }
`;

export const GET_USER_BY_GOOGLE_ID = gql`
  query GetUserByGoogleId($googleId: String!) {
    getUserByGoogleId(googleId: $googleId) {
      id
      email
      name
      picture
      google_id
    }
  }
`;

export const LIST_USERS = gql`
  query ListUsers {
    listUsers {
      users {
        id
        email
        name
        picture
        google_id
      }
    }
  }
`;

// ==================== USER MUTATIONS ====================
export const CREATE_USER = gql`
  mutation CreateUser($input: CreateUserInput!) {
    createUser(input: $input) {
      id
      email
      name
      picture
      google_id
    }
  }
`;

export const CREATE_OR_UPDATE_USER_ADDRESS = gql`
  mutation AddUserAddress($input: UserAddressInput!) {
    AddUserAddress(input: $input) {
      user_id
      street
      city
      state
      postal_code
      country
    }
  }
`;

export const GET_USER_ADDRESS = gql`
  query GetUserAddress($userId: Int!) {
    getUserAddress(userId: $userId) {
      user_id
      street
      city
      state
      postal_code
      country
    }
  }
`;
