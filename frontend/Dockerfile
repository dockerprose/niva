FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html how-it-works.html bring-your-key.html 404.html styles.css app.js main.js /usr/share/nginx/html/
COPY assets /usr/share/nginx/html/assets
EXPOSE 3000
