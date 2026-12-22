FROM nginx:alpine

# 复制构建好的文件到Nginx服务目录
COPY dist/ /usr/share/nginx/html/

# 复制自定义Nginx配置（可选）
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 暴露80端口
EXPOSE 80

# 启动Nginx
CMD ["nginx", "-g", "daemon off;"] 