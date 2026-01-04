require('dotenv').config();
const express = require('express');
const { ApolloServer } = require('apollo-server-express');
const { Neo4jGraphQL } = require('@neo4j/graphql');
const neo4j = require('neo4j-driver');
const { gql } = require('graphql-tag');
const cors = require('cors');

const typeDefs = gql`
type Movie {
  ids: ID! @unique
  title: String!
  description: String
  year: Int
  runtime: Int
  rating: Float
  votes: Int
  revenue: Float
  genres: [Genre!]! @relationship(type:"IN", direction:OUT)
  actors: [Actor!]! @relationship(type:"ACTED_IN", direction:IN)
  directors: [Director!]! @relationship(type:"DIRECTED", direction:IN)
}

type Actor {
  name: String! @unique
  movies:[Movie!]! @relationship(type:"ACTED_IN", direction:OUT)
}

type Director {
  name: String! @unique
  movies:[Movie!]! @relationship(type:"DIRECTED", direction:OUT)
}

type Genre {
  type: String! @unique
  movies:[Movie!]! @relationship(type:"IN", direction:IN)
}


`;

const driver = neo4j.driver(
  process.env.NEO4J_URI || 'bolt://localhost:7687',
  neo4j.auth.basic(process.env.NEO4J_USER || 'neo4j', process.env.NEO4J_PASSWORD || 'password')
);

const neoSchema = new Neo4jGraphQL({ typeDefs, driver });

async function start() {
  const schema = await neoSchema.getSchema();
  const app = express();
  app.use(cors());
  const server = new ApolloServer({
    schema,
  });
  await server.start();
  server.applyMiddleware({ app, path: '/graphql' });
  const port = process.env.PORT || 4000;
  app.listen({ port }, () => {
    console.log(`🚀 Server ready at http://localhost:${port}${server.graphqlPath}`);
  });
}

start().catch(err => { console.error(err); process.exit(1); });
