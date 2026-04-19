const express = require('express');
const fs = require('fs');

let openAPIToGraphQL;
try {
  const cliPath = require.resolve('openapi-to-graphql-cli');
  const cliDir = require('path').dirname(cliPath);
  const openapiToGraphqlPath = require.resolve('openapi-to-graphql', {
    paths: [cliDir]
  });
  openAPIToGraphQL = require(openapiToGraphqlPath);
} catch (e) {
  console.error('Error: Could not load openapi-to-graphql.');
  console.error('Please ensure openapi-to-graphql-cli is properly installed.');
  console.error('Error:', e.message);
  process.exit(1);
}

const oas = JSON.parse(fs.readFileSync('./cleaned_schema.json', 'utf8'));

const app = express();

async function getAuthToken() {
  const http = require('http');

  return new Promise((resolve) => {
    const postData = JSON.stringify({
      email: 'test777@gmail.com',
      password: 'Test123456',
      device_id: 'nodejs-graphql-server'
    });

    const options = {
      hostname: '127.0.0.1',
      port: 8000,
      path: '/api/auth/login/',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(postData)
      }
    };

    const req = http.request(options, (res) => {
      let data = '';
      res.on('data', (chunk) => {
        data += chunk;
      });
      res.on('end', () => {
        try {
          const jsonData = JSON.parse(data);
          if (res.statusCode === 200) {
            resolve(jsonData.access_token || jsonData.token);
          } else {
            console.warn('Warning: Could not get auth token. Status:', res.statusCode);
            resolve(null);
          }
        } catch (error) {
          console.warn('Warning: Could not parse auth token response:', error.message);
          resolve(null);
        }
      });
    });

    req.on('error', (error) => {
      console.warn('Warning: Could not get auth token:', error.message);
      resolve(null);
    });

    req.write(postData);
    req.end();
  });
}

async function startServer() {
  try {
    console.log('Creating GraphQL schema from OpenAPI specification...');

    const authToken = await getAuthToken();
    const headers = {};
    if (authToken) {
      headers['Authorization'] = `Bearer ${authToken}`;
      console.log('Authentication token obtained for Django REST API');
    } else {
      console.warn('Warning: No authentication token. Some endpoints may require authentication.');
    }

    const { schema, report } = await openAPIToGraphQL.createGraphQLSchema(oas, {
      baseUrl: 'http://127.0.0.1:8000',
      fillEmptyResponses: true,
      headers: headers,
    });

    if (report && report.warnings && report.warnings.length > 0) {
      console.log('Schema generation warnings:', report.warnings);
    }

    const cliPath = require.resolve('openapi-to-graphql-cli');
    const cliDir = require('path').dirname(cliPath);
    const expressGraphqlPath = require.resolve('express-graphql', {
      paths: [cliDir]
    });
    const { graphqlHTTP } = require(expressGraphqlPath);

    app.use('/graphql', graphqlHTTP({
      schema: schema,
      graphiql: true,
    }));

    const PORT = 3000;
    app.listen(PORT, () => {
      console.log(`GraphQL server is running on http://localhost:${PORT}/graphql`);
      console.log(`Proxying requests to Django REST API at http://127.0.0.1:8000`);
    });
  } catch (error) {
    console.error('Error creating GraphQL schema:', error);
    process.exit(1);
  }
}

startServer();
