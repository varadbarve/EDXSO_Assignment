FROM node:22-alpine AS build
WORKDIR /web
COPY package*.json ./
RUN npm ci
COPY . .
ARG VITE_API_URL
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

FROM alpine:3.23
RUN apk upgrade --no-cache && apk add --no-cache nginx \
  && ln -sf /dev/stdout /var/log/nginx/access.log && ln -sf /dev/stderr /var/log/nginx/error.log
COPY --from=build /web/dist /usr/share/nginx/html
CMD ["nginx", "-g", "daemon off;"]
