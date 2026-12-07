FROM nginx:1.27-alpine

ENV PORT=80
ENV API_UPSTREAM=https://aplicacao-fullstack-si2-affv.onrender.com
ENV NGINX_ENVSUBST_FILTER=^(PORT|API_UPSTREAM)$

COPY nginx.conf /etc/nginx/templates/default.conf.template
COPY index.html /usr/share/nginx/html/index.html
COPY css /usr/share/nginx/html/css
COPY js /usr/share/nginx/html/js
COPY assets /usr/share/nginx/html/assets
