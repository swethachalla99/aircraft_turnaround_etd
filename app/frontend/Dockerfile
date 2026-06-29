# Build stage
FROM node:20-alpine AS build

WORKDIR /app

# Copy package files
COPY app/frontend/package*.json ./

# Install packages
RUN npm install

# Copy frontend code and assets
COPY app/frontend/ .
COPY data/ /app/data/

# Build React assets
RUN npm run build

# Production serve stage using nginx
FROM nginx:alpine
COPY app/frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
