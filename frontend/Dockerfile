# Stage 1: Install dependencies
FROM node:20-slim AS base
WORKDIR /app
COPY package.json package-lock.json* ./
RUN rm -rf node_modules package-lock.json && npm install

# Stage 2: Development target
FROM base AS dev
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# Stage 3: Build for production
FROM base AS build
COPY . .
RUN npm run build

# Stage 4: Production target
FROM nginx:alpine AS production
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
