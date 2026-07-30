FROM node:20-alpine AS dev

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]


FROM node:20-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

ARG VITE_API_BASE_URL=https://messenger-1087744761151.asia-south1.run.app
ARG VITE_WS_BASE_URL=wss://messenger-1087744761151.asia-south1.run.app
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}
ENV VITE_WS_BASE_URL=${VITE_WS_BASE_URL}

RUN npm run build

FROM nginx:1.27-alpine AS runner

# Cloud Run provides the port to listen on via the PORT env var (default 8080).
# nginx:alpine renders /etc/nginx/templates/*.template with envsubst at startup.
# NGINX_ENVSUBST_FILTER=PORT ensures only ${PORT} is substituted, leaving
# nginx runtime variables like $uri and $host untouched.
ENV PORT=8080
ENV NGINX_ENVSUBST_FILTER=PORT

COPY nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 8080
