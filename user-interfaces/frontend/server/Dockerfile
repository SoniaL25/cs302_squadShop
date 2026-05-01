FROM node:20-alpine AS build

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci --only=production
RUN npm install axios

# Copy application code
COPY . .

# Production stage
FROM node:20-alpine

WORKDIR /app

# Copy node_modules and app from build stage
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app .

ENV NODE_ENV=production
EXPOSE 4000

CMD ["node", "index.js"]