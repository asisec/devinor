FROM node:24.24.0-alpine@sha256:deb5d6677935319519001805859a80efb24b45a7e9e291f574809f3b938eba6f

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts && npm cache clean --force
COPY bridge.mjs exit-on-disconnect.mjs ./

RUN mkdir -p /data /output && chown node:node /data /output
VOLUME /data

ENV NODE_ENV=production \
    DATA_DIR=/data \
    ARTIFACT_DIR=/output \
    BRIDGE_HOST=127.0.0.1 \
    BRIDGE_PORT=49700 \
    BRIDGE_PORT_SCAN=49700-49700

USER node
EXPOSE 49620
CMD ["node", "bridge.mjs"]
