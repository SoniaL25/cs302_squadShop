const express = require('express');
const { ApolloServer } = require('apollo-server-express');
const cors = require('cors');
const typeDefs = require('./schema');
const resolvers = require('./resolvers');

async function startServer() {
  const app = express();
  
  app.use(cors({
    origin: [
      'http://squadshop-frontend.s3-website-ap-southeast-1.amazonaws.com',
      'http://user-service-alb-1831695557.ap-southeast-1.elb.amazonaws.com'
    ],
    credentials: true
  }));
  app.use(express.json());

    app.get('/health', (req, res) => {
    res.status(200).send('OK');
  });

  const server = new ApolloServer({
    typeDefs,
    resolvers,
    context: ({ req }) => {
      return { req };
    },
    formatError: (error) => {
      console.error('GraphQL Error:', error);
      return error;
    },
  });

  await server.start();
  server.applyMiddleware({ 
    app, 
    path: '/graphql',
    cors: false
  });


  const PORT = process.env.PORT || 4000;
  const isLocal = process.env.NODE_ENV !== 'production';
  const HOST = isLocal ? 'localhost' : '0.0.0.0'; // 👈 local vs ECS

  app.listen(PORT, HOST, () => {
    console.log(`🚀 GraphQL Server ready at http://${HOST}:${PORT}${server.graphqlPath}`);
    console.log(`📝 GraphQL Playground: http://${HOST}:${PORT}${server.graphqlPath}`);
    console.log(` Connecting to gRPC Catalog Service at localhost:9090`);
  });

  
}

startServer().catch((error) => {
  console.error('❌ Error starting server:', error);
  process.exit(1);
});