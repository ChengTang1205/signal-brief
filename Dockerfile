FROM node:22-alpine

WORKDIR /app
COPY package.json ./
COPY mcp-stdio ./mcp-stdio

USER node
ENTRYPOINT ["node", "/app/mcp-stdio/index.mjs"]
