# Drive Django GraphQL

A modular Django GraphQL backend for a ride-sharing application.

## Project Structure

```
drivedjangogql/
├── vehicles/              # Vehicle management
│   ├── models.py         # Vehicle models
│   └── schema.py         # Vehicle GraphQL types and mutations
├── user_profile/         # User profile management
│   ├── models.py         # User profile models
│   └── schema.py         # User profile GraphQL types and mutations
├── authentication/       # Authentication
│   └── schema.py         # Auth GraphQL mutations
├── core/                 # Core functionality
│   └── models.py         # Core models
└── drivedjangogql/       # Project configuration
    ├── schema.py         # Main schema combining all app schemas
    ├── settings.py       # Project settings
    └── urls.py          # URL configuration
```

## Setup Instructions

1. Create a virtual environment:
```bash
python -m venv venv
  source venv/Scripts/activate  # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run migrations:
```bash
python manage.py migrate
```

4. Start the development server:
```bash
python manage.py runserver
```

## GraphQL Endpoints

- GraphQL Playground: http://localhost:8000/graphql/
- GraphQL API: http://localhost:8000/graphql/

## Features

- Modular GraphQL implementation
- JWT Authentication
- User profile management
- Vehicle management
- File upload support
- Real-time capabilities (can be extended)

## GraphQL Queries and Mutations

### Authentication
```graphql
mutation {
  login(username: "user", password: "password") {
    token
    refreshToken
    user {
      id
      username
    }
  }
}
```

### Vehicle Management
```graphql
mutation {
  createVehicle(
    make: "Toyota"
    model: "Camry"
    year: 2020
    licensePlate: "ABC123"
    ownerId: "user_id"
  ) {
    vehicle {
      id
      make
      model
    }
  }
}
```

### User Profile
```graphql
mutation {
  updateProfile(
    userId: "user_id"
    phoneNumber: "+1234567890"
    address: "123 Main St"
  ) {
    profile {
      id
      phoneNumber
      address
    }
  }
}
```

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. Include the token in the Authorization header:

```
Authorization: JWT <your_token>
```

## Development

1. Clone the repository
2. Create and activate virtual environment
3. Install dependencies
4. Run migrations
5. Start the development server

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request 